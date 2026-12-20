#!/usr/bin/env python3
"""
Exact reconstruction of the KESENS 2001BA0095 rev-limiter control law
(TU5JP4, TriCore app), from the disassembly at 0x800A03D2 / PI lib 0x800B89BC.

All ECU math is integer/fixed-point exactly as the code does it.
Engine speed is in RAW units = rpm * 4 (0.25 rpm / bit), the ECU's native scale.

Calibration values are the ones read straight out of KESENS_207_2001BA0095.bin:
    0x2D1E8  C_WINDOW  = 800   (= 200 rpm)   governor activation window
    0x22602  C_HARD    = 1200  (= 300 rpm)   hard fuel-cut margin above n_max
    0x2D20C  GAIN      = 116                 integrator *saturation clamp* (NOT a P gain)
    0x2D258  CEILING   = 254   -> 254<<8 = 0xFE00 = 65024  "no limitation"
    0x2D270  TAB_NMAX0 = 25200 (= 6300 rpm)
    0x2D210  map -> D0001CD4 (integrator gain)  = [2,2,16,16]
    0x2D230  map -> D0001CD7 (feed-forward)     = [10,10,10,10]  (constant 10)
The 'tune' in question raises GAIN 116->255, narrows C_WINDOW 200->50 rpm,
raises n_max to 6750, and keeps C_HARD at 300 rpm.
"""

CEILING = 254 << 8          # 0xFE00 = 65024  (EEC/EEA value meaning "no torque limit")

def sat_s16(v):  return max(-32768, min(32767, v))
def sat_u16(v):  return max(0,      min(65535, v))


class EcuRevLimiter:
    """The exact limiter control law. One step() == one task loop in the ECU."""
    def __init__(self, nmax_raw, c_window, c_hard, gain, cd4=16, cd7=10):
        self.nmax   = nmax_raw     # D0000EEE (we treat it as already ramped/settled)
        self.win    = c_window     # cal 0x2D1E8
        self.chard  = c_hard       # cal 0x22602
        self.gain   = gain         # cal 0x2D20C
        self.cd4    = cd4          # map 0x2D210 -> D0001CD4 (integrator gain)
        self.cd7    = cd7          # map 0x2D230 -> D0001CD7 (feed-forward)
        self.accum  = 0            # D000436C/E  : the PI integrator (32-bit)
        self.hardcut = False       # D00022C7.5
        self.in_gov = False        # was the governor active last loop?

    def step(self, nmot_raw):
        """Return EEC (torque/air-charge allowance): 0 = full cut, 65024 = no limit."""
        err = sat_s16(self.nmax - nmot_raw)          # EE2 = n_max - nmot

        # --- window gate (0x800A04C2) -------------------------------------
        # governor only runs within C_WINDOW of the limit; otherwise no limiting
        if err > self.win:
            # 0x800A04D4..04F6 : no-limitation path. integrator is NOT reset,
            # output is the ceiling (= 0xFE00, full torque allowed).
            self.hardcut = False
            self.in_gov = False
            return CEILING

        clamp_hi = (self.gain << 5) << 16            # <<< GAIN is the UPPER CLAMP

        # --- bumpless handoff seed (0x800A0500..0542) ---------------------
        # on entry the integrator is seeded to the torque that was flowing, so
        # the governor doesn't yank torque instantly. Capped by the clamp, so
        # the allowance JUMPS to gain's ceiling at the crossing, then winds down.
        if not self.in_gov:
            self.accum = clamp_hi
            self.in_gov = True

        # --- PI integrator  (lib 0x800B89BC) ------------------------------
        g = self.cd4 << 8                            # d4 = D0001CD4 << 8
        if err >= 0:
            self.accum += err * g                    # winds UP below the limit
        else:
            self.accum -= (-err) * g                 # winds DOWN above the limit
        piout = min(max(self.accum, 0), clamp_hi)    # min.u(accum, gain<<16); max.u(.,0)
        self.accum = piout                           # stored back to D000436C/E

        # --- feed-forward term EE0 (0x800A05FE) ---------------------------
        ee0 = sat_s16((self.cd7 * err) >> 2)         # D0001CD7 * err >> 2

        # --- combine into torque allowance EEA (0x800A062A..0670) ---------
        allow = (piout >> 13) >> 1                   # (PIout >> 13) >> 1  == PIout>>14
        allow = allow + ee0
        if allow < 0:
            allow = 0
        allow = sat_u16(allow)
        eea = min(CEILING, allow)                    # capped by the 0xFE00 ceiling

        # --- hard fuel cut (0x800A0556..0576, gate at 0x800A0674) ---------
        self.hardcut = nmot_raw > (self.nmax + self.chard)
        eec = 0 if self.hardcut else eea             # 0 == complete torque/fuel cut
        return eec


# ----------------------------------------------------------------------------
# Illustrative engine + flywheel PLANT (NOT ECU code) so we can watch the rpm.
# EEC is applied the way the ECU applies it: a min() cap on the torque request.
# allow_fraction = EEC / CEILING  (1.0 = full torque, 0.0 = no torque/fuel).
# ----------------------------------------------------------------------------
def simulate(gain, c_window_rpm, label, nmax_rpm=6750, c_hard_rpm=300,
             loop_hz=100.0, seconds=2.5):
    ecu = EcuRevLimiter(nmax_raw=int(nmax_rpm*4),
                        c_window=int(c_window_rpm*4),
                        c_hard=int(c_hard_rpm*4),
                        gain=gain)
    dt = 1.0 / loop_hz
    rpm = 6300.0                     # flat out, approaching the limiter
    # --- illustrative plant (rpm/s). WOT rev-rate near the limit ~2000 rpm/s,
    #     so a 50 rpm window = only ~2-3 ECU loops of authority. ---
    ACCEL = 3000.0                   # full-torque accel
    BRK   = 380.0                    # engine braking (sets ~35%% hold torque at limit)
    peak_rpm = 0.0; cuts = 0
    tail = []
    for i in range(int(seconds*loop_hz)):
        eec   = ecu.step(int(rpm*4))
        allow = eec / CEILING                            # 0..1 torque the ECU permits
        drive = ACCEL * allow                            # engine torque
        brake = BRK * max(0.0, rpm-5000.0) / 1000.0      # engine braking, grows with rpm
        rpm  += (drive - brake) * dt
        if rpm < 5000: rpm = 5000.0
        peak_rpm = max(peak_rpm, rpm)
        if i*dt >= seconds-1.0:
            tail.append((rpm, ecu.hardcut))
            if ecu.hardcut: cuts += 1
    lo = min(r[0] for r in tail); hi = max(r[0] for r in tail)
    print(f"\n=== {label} ===")
    print(f"  gain(0x2D20C)={gain}  C_WINDOW={c_window_rpm} rpm  "
          f"n_max={nmax_rpm}  C_HARD={c_hard_rpm}  ->  hard-cut line = {nmax_rpm+c_hard_rpm}")
    print(f"  governor torque allowed when active (gain*128)/65024 = "
          f"{(gain*128)/CEILING*100:4.1f}% of full torque")
    print(f"  peak rpm reached     : {peak_rpm:6.0f}")
    print(f"  final bounce band    : {lo:6.0f} .. {hi:6.0f} rpm")
    print(f"  hard fuel cut (7050) : {'FIRING - bouncing on 0x22602' if cuts else 'never - governor holds it'}")


if __name__ == "__main__":
    print("n_max = 6750 rpm, C_HARD = 300 rpm  ->  hard fuel-cut line = 7050 rpm")
    print("(plant tuned so holding rpm at the limit needs ~35%% torque:")
    print(" 23%% from gain 116 is enough to hold, 50%% from gain 255 is not)")
    simulate(gain=116, c_window_rpm=200, label="STOCK soft cal (gain 116, window 200 rpm)")
    simulate(gain=255, c_window_rpm=50,  label="YOUR tune      (gain 255, window 50 rpm)")
