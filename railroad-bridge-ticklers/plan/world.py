"""Stage table + static cards. Local metres (track along +x, centre line y=0, rail top z~0.2, camera sits on the -y side).
Stage k lives at world origin (0, 400*k, 0). Characters are STATIC cards (user rule): only the camera moves.
CARD_M_PER_PX = 2.0 m / 938 px, so every standing card is ~2 m tall."""
CARD_M_PER_PX = 2.0 / 938.0
STAGES = {
    1: "gantry_day", 2: "platform_day", 3: "boxcars_winter", 4: "night_tunnel_bridge", 5: "night_steam_lantern",
    6: "warning_gantry_day", 7: "cords_closeup", 8: "ticklers_day", 9: "payoff_slap", 10: "payoff_flat",
}
def origin(stage): return (0.0, 400.0 * stage, 0.0)

# (png name, x, y, z)  - bottom-centre of the card (feet), card is a flat plane facing the camera
CARDS = {
    1: [("worker_a", -0.4, -4.9, 5.6), ("worker_b", 0.7, -4.4, 5.6)],
    2: [("passenger_m", -2.0, -3.0, 1.0), ("passenger_f", 0.1, -3.5, 1.0), ("passenger_k", 2.2, -2.9, 1.0)],
    3: [("brakeman_crank", 10.2, 0.0, 3.3), ("brakeman_stand", 16.5, 0.0, 3.3), ("brakeman_crank", 30.0, 0.0, 3.3)],
    4: [],
    5: [("crewman_a", -0.3, 0.0, 3.3), ("crewman_b", -2.3, 0.0, 3.3)],
    6: [("worker_b", -2.8, -4.6, 0.0)],
    7: [],
    8: [("worker_a", -1.4, -5.0, 0.0), ("worker_b", 1.2, -5.5, 0.0)],
    9: [("brakeman_stand", -6.0, 0.0, 3.3)],      # rides the train: x(t) = -6 + 1.6 t  (see RIDERS)
    10: [("brakeman_flat", 0.0, 0.0, 3.3)],       # rides the train: x(t) = 0 + 3 t
}
# stage -> (start_x, speed m/s) for things carried by the train (cards, boxcar). Camera tracks the same line.
RIDERS = {9: (-6.0, 1.6), 10: (0.0, 3.0)}
# anchors inside a card, in px of the cropped PNG (read from cards/png/_meta.json)
