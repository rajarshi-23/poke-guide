from flask import Flask, render_template, request, jsonify
from pokemon_helpers import *
import random

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/terminal')
def terminal():
    return render_template('terminal.html')

@app.route('/moves')
def moves():
    return render_template('moves.html')

@app.route('/matchups')
def matchups():
    return render_template('matchups.html')

@app.route('/terminal/execute', methods=['POST'])
def execute_command():
    command = request.json.get('command', '').strip()
    
    try:
        if command.endswith(' moves') or ' moves ' in command:
            # Handle "\pikachu moves", "\pikachu fire moves", "\pikachu moves 5", "\pikachu fire moves 10"
            parts = command.replace('\\', '').split()
            moves_index = parts.index('moves')
            pokemon = parts[0]
            
            # Check for type and limit
            move_type = None
            limit = 10
            
            # If there's something between pokemon and moves, it's the type
            if moves_index > 1:
                move_type = parts[1]
            
            # If there's something after moves, it's the limit
            if len(parts) > moves_index + 1 and parts[moves_index + 1].isdigit():
                limit = min(int(parts[moves_index + 1]), 50)
            
            if move_type:
                results = get_moves_of_type(pokemon, move_type)
                if not results:
                    return jsonify({'result': f"Could not find any {move_type}-type moves for {pokemon}"})
                random.shuffle(results)
                return jsonify({'result': f"{pokemon} can learn these {move_type} moves: {', '.join(results[:limit])}" + (f" (+{len(results)-limit} more)" if len(results) > limit else "")})
            else:
                results = get_moves(pokemon)
                if not results:
                    return jsonify({'result': f"Could not find any data on {pokemon}"})
                random.shuffle(results)
                return jsonify({'result': f"{pokemon} can learn: {', '.join(results[:limit])}" + (f" (+{len(results)-limit} more)" if len(results) > limit else "")})
        
        elif command.startswith('\\weak-to '):
            parts = command.split()
            target = parts[1]
            result_type = parts[2] if len(parts) > 2 else 'pokemon'
            limit = 10
            
            # Find limit (optional parameter)
            for part in parts[3:]:
                if part.isdigit():
                    limit = min(int(part), 50)
                    break
            
            if result_type == 'pokemon':
                results = weak_pokemon_against_type(target)
                if not results:
                    return jsonify({'result': f"Could not find Pokemon weak to {target}"})
                random.shuffle(results)
                return jsonify({'result': f"Pokemon weak to {target}: {', '.join(results[:limit])}"})
            elif result_type == 'type':
                results = types_weak_against_pokemon(target)
                if not results:
                    return jsonify({'result': f"Could not find types weak to {target}"})
                random.shuffle(results)
                return jsonify({'result': f"Types weak to {target}: {', '.join([r for r in results[:limit]])}"})
        
        elif command.startswith('\\strong-against '):
            parts = command.split()
            target = parts[1]
            result_type = parts[2] if len(parts) > 2 else 'pokemon'
            limit = 10
            
            # Find limit (optional parameter)
            for part in parts[3:]:
                if part.isdigit():
                    limit = min(int(part), 50)
                    break
            
            if result_type == 'type':
                results = types_strong_against(target) if target.lower() in ['fire', 'water', 'grass', 'electric', 'psychic', 'ice', 'dragon', 'dark', 'fairy', 'fighting', 'poison', 'ground', 'flying', 'bug', 'rock', 'ghost', 'steel', 'normal'] else types_strong_against_pokemon(target)
                if not results:
                    return jsonify({'result': f"Could not find types strong against {target}"})
                random.shuffle(results)
                return jsonify({'result': f"Types strong against {target}: {', '.join(results[:limit])}"})
            elif result_type == 'pokemon':
                results = strong_pokemon_against_type(target) if target.lower() in ['fire', 'water', 'grass', 'electric', 'psychic', 'ice', 'dragon', 'dark', 'fairy', 'fighting', 'poison', 'ground', 'flying', 'bug', 'rock', 'ghost', 'steel', 'normal'] else strong_pokemon_against_pokemon(target)
                if not results:
                    return jsonify({'result': f"Could not find Pokemon strong against {target}"})
                random.shuffle(results)
                return jsonify({'result': f"Pokemon strong against {target}: {', '.join(results[:limit])}"})
        
        elif command.startswith('\\learns '):
            parts = command.split()
            move = parts[1]
            type_filter = None
            limit = 15
            
            # Parse optional type and limit
            for i, part in enumerate(parts[2:], 2):
                if part.isdigit():
                    limit = min(int(part), 50)
                elif not type_filter and part.lower() in ['fire', 'water', 'grass', 'electric', 'psychic', 'ice', 'dragon', 'dark', 'fairy', 'fighting', 'poison', 'ground', 'flying', 'bug', 'rock', 'ghost', 'steel', 'normal']:
                    type_filter = part
            
            if type_filter:
                results = suggest_pokemon(type_filter, move, limit * 2)  # Get more for randomization
                if not results:
                    return jsonify({'result': f"Could not find {type_filter} Pokemon that learn {move}"})
                random.shuffle(results)
                return jsonify({'result': f"{type_filter} Pokemon that learn {move}: {', '.join(results[:limit])}"})
            else:
                results = pokemons_that_learn_move(move)
                if not results:
                    return jsonify({'result': f"Could not find Pokemon that learn {move}"})
                random.shuffle(results)
                return jsonify({'result': f"Pokemon that learn {move}: {', '.join(results[:limit])}" + (f" (+{len(results)-limit} more)" if len(results) > limit else "")})
        
        else:
            return jsonify({'error': 'Unknown command. Type \\help for available commands.'})
            
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'})

@app.route('/moves/pokemon', methods=['POST'])
def get_pokemon_moves_api():
    data = request.json
    pokemon = data.get('pokemon', '').strip()
    move_type = data.get('moveType', '').strip()
    limit = min(data.get('limit', 20), 50)  # Max 50
    
    try:
        if move_type:
            move_list = get_moves_of_type(pokemon, move_type)
        else:
            move_list = get_moves(pokemon)
        
        random.shuffle(move_list)  # Randomize results
        enhanced_moves = []
        for move in move_list[:limit]:
            move_type_result = get_move_type(move)
            enhanced_moves.append({"name": move, "type": move_type_result})
        
        return jsonify({'moves': enhanced_moves})
    except Exception as e:
        return jsonify({'error': f'Could not find moves for {pokemon}'})

@app.route('/moves/learners', methods=['POST'])
def get_move_learners_api():
    data = request.json
    move = data.get('move', '').strip()
    pokemon_type = data.get('pokemonType', '').strip()
    limit = min(data.get('limit', 20), 50)  # Max 50
    
    try:
        if pokemon_type:
            pokemon_list = suggest_pokemon(pokemon_type, move, limit * 2)  # Get more for randomization
        else:
            pokemon_list = pokemons_that_learn_move(move)
        
        random.shuffle(pokemon_list)  # Randomize results
        enhanced_pokemon = []
        for pokemon in pokemon_list[:limit]:
            types = get_pokemon_types(pokemon)
            enhanced_pokemon.append({"name": pokemon, "types": types})
        
        return jsonify({'pokemon': enhanced_pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon that learn {move}'})

@app.route('/matchups/type-strong', methods=['POST'])
def type_strong_matchup():
    type_name = request.json.get('type', '')
    try:
        types = types_strong_against(type_name)
        return jsonify({'types': types})
    except Exception as e:
        return jsonify({'error': f'Could not find types strong against {type_name}'})

@app.route('/matchups/type-weak', methods=['POST'])
def type_weak_matchup():
    type_name = request.json.get('type', '')
    try:
        types = types_weak_against(type_name)
        return jsonify({'types': types})
    except Exception as e:
        return jsonify({'error': f'Could not find types weak against {type_name}'})

@app.route('/matchups/pokemon-strong', methods=['POST'])
def pokemon_strong_matchup():
    pokemon_name = request.json.get('pokemon', '')
    limit = min(request.json.get('limit', 15), 50)
    try:
        pokemon_list = strong_pokemon_against_pokemon(pokemon_name)
        random.shuffle(pokemon_list)
        enhanced_pokemon = []
        for pokemon in pokemon_list[:limit]:
            types = get_pokemon_types(pokemon)
            enhanced_pokemon.append({"name": pokemon, "types": types})
        return jsonify({'pokemon': enhanced_pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon strong against {pokemon_name}'})

@app.route('/matchups/pokemon-weak', methods=['POST'])
def pokemon_weak_matchup():
    pokemon_name = request.json.get('pokemon', '')
    limit = min(request.json.get('limit', 15), 50)
    try:
        pokemon_list = weak_pokemon_against_pokemon(pokemon_name)
        random.shuffle(pokemon_list)
        enhanced_pokemon = []
        for pokemon in pokemon_list[:limit]:
            types = get_pokemon_types(pokemon)
            enhanced_pokemon.append({"name": pokemon, "types": types})
        return jsonify({'pokemon': enhanced_pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon weak against {pokemon_name}'})

@app.route('/matchups/type-vs-pokemon-weak', methods=['POST'])
def type_vs_pokemon_weak():
    type_name = request.json.get('type', '')
    limit = min(request.json.get('limit', 15), 50)
    try:
        pokemon_list = weak_pokemon_against_type(type_name)
        random.shuffle(pokemon_list)
        enhanced_pokemon = []
        for pokemon in pokemon_list[:limit]:
            types = get_pokemon_types(pokemon)
            enhanced_pokemon.append({"name": pokemon, "types": types})
        return jsonify({'pokemon': enhanced_pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon weak to {type_name}'})

@app.route('/matchups/type-vs-pokemon-strong', methods=['POST'])
def type_vs_pokemon_strong():
    type_name = request.json.get('type', '')
    limit = min(request.json.get('limit', 15), 50)
    try:
        pokemon_list = strong_pokemon_against_type(type_name)
        random.shuffle(pokemon_list)
        enhanced_pokemon = []
        for pokemon in pokemon_list[:limit]:
            types = get_pokemon_types(pokemon)
            enhanced_pokemon.append({"name": pokemon, "types": types})
        return jsonify({'pokemon': enhanced_pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon strong against {type_name}'})

# Remove old route
@app.route('/matchups/type-vs-pokemon', methods=['POST'])
def type_vs_pokemon_matchup():
    type_name = request.json.get('type', '')
    try:
        pokemon = weak_pokemon_against_type(type_name)[:15]
        return jsonify({'pokemon': pokemon})
    except Exception as e:
        return jsonify({'error': f'Could not find Pokemon weak to {type_name}'})

@app.route('/matchups/pokemon-vs-type-strong', methods=['POST'])
def pokemon_vs_type_strong():
    pokemon_name = request.json.get('pokemon', '')
    try:
        types = types_strong_against_pokemon(pokemon_name)
        return jsonify({'types': types})
    except Exception as e:
        return jsonify({'error': f'Could not find types strong against {pokemon_name}'})

@app.route('/matchups/pokemon-vs-type-weak', methods=['POST'])
def pokemon_vs_type_weak():
    pokemon_name = request.json.get('pokemon', '')
    try:
        types = types_weak_against_pokemon(pokemon_name)
        return jsonify({'types': types})
    except Exception as e:
        return jsonify({'error': f'Could not find types weak against {pokemon_name}'})

if __name__ == '__main__':
    app.run(debug=True)
