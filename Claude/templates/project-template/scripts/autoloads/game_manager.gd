extends Node

## Global game state manager (autoload singleton)

signal game_state_changed(new_state: String)

var current_state: String = "menu"
var score: int = 0

func change_state(new_state: String) -> void:
	current_state = new_state
	game_state_changed.emit(new_state)

func reset() -> void:
	score = 0
	current_state = "menu"
