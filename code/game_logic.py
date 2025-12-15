ACTION_RELOADS = ["RELOAD_P1", "RELOAD_P2"] 

def resolve_round(player1_state, player2_state, p1_action, p2_action):
    """Resuelve la ronda con las reglas de vaquero JvJ."""
    
    p1_loaded = player1_state.has_loaded
    p2_loaded = player2_state.has_loaded

    p1_dead = False
    p2_dead = False
    
    # 1. Identificar acciones válidas/protectoras
    p1_shoots_valid = (p1_action == "SHOOT") and p1_loaded
    p2_shoots_valid = (p2_action == "SHOOT") and p2_loaded
    p1_covers = (p1_action == "COVER")
    p2_covers = (p2_action == "COVER")

    # 2. Ejecutar Recarga y Descarga (afectan el estado de carga)
    if p1_action in ACTION_RELOADS and not player1_state.has_loaded:
        player1_state.has_loaded = True
    if p2_action in ACTION_RELOADS and not player2_state.has_loaded:
        player2_state.has_loaded = True

    if p1_shoots_valid: player1_state.has_loaded = False
    if p2_shoots_valid: player2_state.has_loaded = False

    # 3. Evaluar Muerte (afecta el estado de vida)
    if p2_shoots_valid and not p1_covers:
        p1_dead = True
    if p1_shoots_valid and not p2_covers:
        p2_dead = True
        
    # Regla especial: Si ambos disparan válidamente
    if p1_shoots_valid and p2_shoots_valid:
         p1_dead = True
         p2_dead = True
    
    # 4. Actualizar Vidas y Mensajes
    round_result = []
    if p1_dead:
        player1_state.lives -= 1
        player1_state.alive = player1_state.lives > 0
        round_result.append("¡P1 ha muerto!")
    if p2_dead:
        player2_state.lives -= 1
        player2_state.alive = player2_state.lives > 0
        round_result.append("¡P2 ha muerto!")
    if not p1_dead and not p2_dead:
        round_result.append("Nadie ha muerto. Continúa el juego.")
        
    return " | ".join(round_result)