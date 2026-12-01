import time
import math
import csv
import json
import hashlib
import os
import random


class UnifiedMasterInfrastructureEngine:
    def __init__(self, log_filename="uheh_unified_telemetry.csv"):
        self.start_time = time.time()
        self.filename = log_filename

        # 1. Golden-Ratio Ferro-Copper Hexagonal Pack & Au(+)/Ag(-) Bus
        self.phi = 1.61803399
        self.series_s = 96
        self.parallel_p = 12
        self.v_pack = 307.2
        self.c_pack_ah = 96.0
        self.e_pack_wh = 29491.2
        self.r_pack_mohm = 32.0
        self.eta_charge = 0.90
        self.eta_phase = 0.90
        self.soc = 0.220000
        self.soc_cutoff = 0.22
        self.soc_reconnect = 0.28
        self.main_load_closed = False

        # 2. Structural & Thermal Benchmarks (24'x44' Baseline, 1/16" Precision)
        self.footprint_ft = (24, 44)
        self.saddle_stations_48in = 12
        self.hemp_carbon_bond_drop_k = 1.11
        self.diamond_spreading_k_per_w = 0.50
        self.hvac_static_drop_reduction_pct = 73.3

        # 3. Water Tower, Ambient Harvesting & 3-Loop Filtration
        self.ambient_water_lph = 4.5
        self.di_water_tds_ppm = 1.8
        self.tower_head_ft = 20.0
        self.tower_pressure_psi = round(self.tower_head_ft * 0.433, 2)

        # 4. Subsea 2,500ft UHEH Matrix States
        self.ballast_vent_active = False
        self.riser_brake_pct = 0.0
        self.anchor_tension_kn = 450.0
        self.relief_valve_open_pct = 0.0
        self.filter_back_pressure_psi = 12.0
        self.flush_valve_active = False
        self.stuck_valve_fault_active = False
        self.fault_timer = 0

        self.tick = 0
        self.initialize_csv()

    def initialize_csv(self):
        headers = [
            "Tick", "Timestamp_s", "SoC", "Main_Load_Closed",
            "Solar_W", "Wind_W", "Hydro_W", "Total_In_W",
            "Delivered_W", "Trickle_Out_W", "Net_Storage_W",
            "H2_Active_W", "H2_Output_LPH", "Ambient_Water_LPH",
            "Subsea_PSI", "Subsea_Riser_Vel_ms", "Thermocline_C",
            "Anchor_Tension_kN", "ADC_0x0F01_Airflow", "ADC_0x0F02_Filter",
            "ADC_0x0F03_MHD", "ADC_0x0F04_Condensate"
        ]
        with open(self.filename, mode="w", newline="") as f:
            csv.writer(f).writerow(headers)

    def step_surface_and_storage(self, dt_sec=60.0):
        if self.tick == 0:
            p_solar, p_wind, p_hydro = 100.0, 80.0, 60.0
        else:
            p_solar = round(max(0.0, 1800.0 + 1600.0 * math.sin(self.tick * 0.25)), 1)
            p_wind = round(max(0.0, 650.0 + 350.0 * math.cos(self.tick * 0.35)), 1)
            p_hydro = round(420.0 + 60.0 * math.sin(self.tick * 0.15), 1)

        p_total_in = round(p_solar + p_wind + p_hydro, 1)
        p_delivered = round(p_total_in * self.eta_charge, 1)

        if self.soc <= self.soc_cutoff:
            self.main_load_closed = False
        elif self.soc >= self.soc_reconnect:
            self.main_load_closed = True

        if self.soc <= self.soc_cutoff and p_delivered < 25.0:
            p_trickle_in, p_trickle_out, p_phase_loss = 0.0, 0.0, 0.0
        else:
            p_trickle_in, p_trickle_out, p_phase_loss = 25.0, 22.5, 2.5

        if self.main_load_closed:
            p_load_active = 850.0
            surplus_w = max(0.0, p_delivered - p_trickle_in - p_load_active)
            if self.di_water_tds_ppm < 5.0 and surplus_w > 200.0:
                p_h2_active = round(min(surplus_w, 2400.0), 1)
            else:
                p_h2_active = 0.0
        else:
            p_load_active = 0.0
            p_h2_active = 0.0

        h2_lph = round(p_h2_active / 4.8, 2)
        p_net_storage_w = round(p_delivered - p_trickle_in - p_load_active - p_h2_active, 1)

        delta_wh = p_net_storage_w * (dt_sec / 3600.0)
        self.soc = round(max(0.0, min(1.0, self.soc + (delta_wh / self.e_pack_wh))), 6)

        return {
            "p_solar": p_solar, "p_wind": p_wind, "p_hydro": p_hydro,
            "p_total_in": p_total_in, "p_delivered": p_delivered,
            "p_trickle_in": p_trickle_in, "p_phase_out": p_trickle_out,
            "p_phase_loss": p_phase_loss, "p_load_active": p_load_active,
            "p_h2_active": p_h2_active, "h2_lph": h2_lph,
            "p_net_storage_w": p_net_storage_w
        }

    def step_subsea_and_registers(self):
        psi = round(1100.0 + (60.0 * math.sin(self.tick * 0.2)), 1)
        vel = round(35.0 + (15.0 * math.cos(self.tick * 0.5)), 1)
        temp_c = round(4.0 + (0.1 * math.sin(self.tick * 0.8)), 2)
        self.anchor_tension_kn = round(450.0 + (85.0 * math.sin(self.tick * 0.4)), 1)

        flags = []
        if not self.stuck_valve_fault_active and random.random() < 0.05:
            self.stuck_valve_fault_active = True
            self.fault_timer = 2

        if self.stuck_valve_fault_active:
            self.fault_timer -= 1
            flags.append("[FAULT MATRIX] Subsea ballast valve stuck OPEN — recovery pump engaged.")
            if self.fault_timer <= 0:
                self.stuck_valve_fault_active = False
        elif psi > 1150.0:
            self.ballast_vent_active = True
            flags.append("[OVERRIDE] Subsea depth > 1,150 PSI — venting ballast.")
        else:
            self.ballast_vent_active = False

        if vel > 45.0:
            self.riser_brake_pct = 75.0
            self.relief_valve_open_pct = min(100.0, round((vel - 45.0) * 20.0, 1))
            flags.append(f"[OVERRIDE] H2 riser velocity {vel} m/s — electromagnetic brake 75%.")
        else:
            self.riser_brake_pct = max(0.0, round((vel - 30.0) * 5.0, 1))
            self.relief_valve_open_pct = 0.0

        self.filter_back_pressure_psi = round(self.filter_back_pressure_psi + 0.45, 2)
        if self.filter_back_pressure_psi > 22.0:
            self.flush_valve_active = True
            self.filter_back_pressure_psi = 5.0
            flags.append("[AUTOMATION] 3-Loop filter backwash flush cycle triggered.")
        else:
            self.flush_valve_active = False

        registers = {
            "0x0F01_AIRFLOW": 2048,
            "0x0F02_FILTER_SAT": 1365,
            "0x0F03_MHD_FREQ": 2048,
            "0x0F04_CONDENSATE": 2728,
        }

        return {
            "psi": psi, "vel": vel, "temp_c": temp_c,
            "registers": registers, "flags": flags
        }

    def generate_manifest_seal(self, surf, sub):
        payload = {
            "schema": "master-infrastructure-unified-v2",
            "licenses": {
                "hardware_and_blueprints": "CERN-OHL-S-2.0",
                "technical_documentation": "CC-BY-SA-4.0"
            },
            "pack_specs": {
                "config": f"{self.series_s}S x {self.parallel_p}P",
                "v_pack": self.v_pack,
                "c_pack_ah": self.c_pack_ah,
                "e_pack_wh": self.e_pack_wh,
                "r_pack_mohm": self.r_pack_mohm,
                "soc_cutoff": self.soc_cutoff,
                "soc_reconnect": self.soc_reconnect
            },
            "state": {
                "tick": self.tick,
                "soc": self.soc,
                "main_load_closed": self.main_load_closed,
                "net_storage_w": surf["p_net_storage_w"],
                "h2_lph": surf["h2_lph"],
                "subsea_psi": sub["psi"],
                "registers_3v3_12bit": sub["registers"]
            }
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        sha256_seal = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        payload["manifest_sha256"] = sha256_seal
        return payload

    def run(self):
        print("=== UNIFIED HEMP-CARBON OFF-GRID & SUBSEA UHEH MASTER ENGINE ===")
        print("Licenses: Hardware = CERN-OHL-S-2.0 | Docs = CC-BY-SA-4.0")
        print(f"CSV Log:  {os.path.abspath(self.filename)}\n")

        try:
            while True:
                self.tick += 1
                ts = round(time.time() - self.start_time, 1)
                surf = self.step_surface_and_storage(dt_sec=60.0)
                sub = self.step_subsea_and_registers()

                with open(self.filename, mode="a", newline="") as f:
                    csv.writer(f).writerow([
                        self.tick, ts, self.soc, self.main_load_closed,
                        surf["p_solar"], surf["p_wind"], surf["p_hydro"],
                        surf["p_total_in"], surf["p_delivered"], surf["p_phase_out"],
                        surf["p_net_storage_w"], surf["p_h2_active"], surf["h2_lph"],
                        self.ambient_water_lph, sub["psi"], sub["vel"], sub["temp_c"],
                        self.anchor_tension_kn,
                        sub["registers"]["0x0F01_AIRFLOW"],
                        sub["registers"]["0x0F02_FILTER_SAT"],
                        sub["registers"]["0x0F03_MHD_FREQ"],
                        sub["registers"]["0x0F04_CONDENSATE"]
                    ])

                print(f"[Tick {self.tick} | {ts}s] SoC: {self.soc*100:.4f}% | Main Load Closed: {self.main_load_closed}")
                print(f"  [Power Bus] Solar {surf['p_solar']}W + Wind {surf['p_wind']}W + Hydro {surf['p_hydro']}W -> Net Storage: {surf['p_net_storage_w']}W")
                print(f"  [H2 & AWH]  H2 Active: {surf['p_h2_active']}W ({surf['h2_lph']} L/h) | AWH: {self.ambient_water_lph} L/h | Tower: {self.tower_pressure_psi} PSI")
                print(f"  [Subsea]    Depth Head: {sub['psi']} PSI | Riser: {sub['vel']} m/s | Thermocline: {sub['temp_c']}°C | Mooring: {self.anchor_tension_kn} kN")

                if self.tick == 1:
                    sealed = self.generate_manifest_seal(surf, sub)
                    print(f"  [SHA-256]   {sealed['manifest_sha256']}")

                for flag in sub["flags"]:
                    print(f"  \033[93m{flag}\033[0m")

                print("-" * 84)
                time.sleep(1)
        except KeyboardInterrupt:
