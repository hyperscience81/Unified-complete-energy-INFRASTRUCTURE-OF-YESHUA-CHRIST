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
        self.footprint_ft = (24, 44)
        self.saddle_stations_48in = 12
        self.hemp_carbon_bond_drop_k = 1.11
        self.diamond_spreading_k_per_w = 0.50
        self.hvac_static_drop_reduction_pct = 73.3
        self.ambient_water_lph = 4.5
        self.di_water_tds_ppm = 1.8
        self.tower_head_ft = 20.0
        self.tower_pressure_psi = round(self.tower_head_ft * 0.433, 2)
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

