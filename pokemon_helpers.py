from neo4j import GraphDatabase

uri = "bolt://localhost:7687"
username = "neo4j"
password = "12345678"
driver = GraphDatabase.driver(uri, auth=(username, password))

def get_moves(pokemon_name):
    query = """
    MATCH (p:Pokemon {name: $name})-[:CAN_USE]->(m:Move)
    RETURN m.name AS move
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, name=pokemon_name)
        return [record["move"] for record in result]

def get_moves_of_type(pokemon_name, move_type):
    query = """
    MATCH (p:Pokemon {name: $name})-[:CAN_USE]->(m:Move)-[:IS_TYPE]->(t:Type {name: $type})
    RETURN m.name AS move
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, name=pokemon_name, type=move_type)
        return [record["move"] for record in result]

def effective_against(type_name):
    query = """
    MATCH (t:Type {name: $type})<-[:EFFECTIVE_AGAINST {multiplier: 2.0}]-(attacker:Type)
    RETURN attacker.name AS strong_type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["strong_type"] for record in result]

def weak_pokemon_against_type(type_name):
    query = """
    MATCH (atk:Pokemon)-[:HAS_TYPE]->(atkType:Type),
          (def:Type {name: $type})
    OPTIONAL MATCH (atkType)-[rel:EFFECTIVE_AGAINST]->(def)
    WITH atk, COALESCE(rel.multiplier, 1.0) AS m
    WITH atk.name AS pokemon, max(m) AS best_effectiveness
    WHERE best_effectiveness < 1.0
    RETURN DISTINCT pokemon
    ORDER BY pokemon
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["pokemon"] for record in result]

def suggest_pokemon(type_name, move_name, limit=5):
    query = """
    MATCH (p:Pokemon)-[:HAS_TYPE]->(t:Type {name: $type}),
          (p)-[:CAN_USE]->(m:Move {name: $move})
    RETURN p.name AS pokemon
    LIMIT $limit
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name, move=move_name, limit=limit)
        return [record["pokemon"] for record in result]

def weak_pokemon_against_pokemon(pokemon_name):
    query = """
    MATCH (target:Pokemon {name: $pokemon})-[:HAS_TYPE]->(targetType:Type)
    MATCH (p:Pokemon)-[:HAS_TYPE]->(defType:Type)
    MATCH (defType)-[rel:EFFECTIVE_AGAINST]->(targetType)
    WITH p, collect(rel.multiplier) AS multipliers
    WITH p.name AS pokemon, reduce(total=1.0, m IN multipliers | total * m) AS effectiveness
    WHERE effectiveness < 1.0
    RETURN DISTINCT pokemon
    ORDER BY pokemon
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, pokemon=pokemon_name)
        return [record["pokemon"] for record in result]

def strong_pokemon_against_type(type_name):
    query = """
    MATCH (def:Type {name: $type})<-[:HAS_TYPE]-(p:Pokemon),
          (atkType:Type)<-[:HAS_TYPE]-(atk:Pokemon)
    MATCH (atkType)-[rel:EFFECTIVE_AGAINST]->(def)
    WITH atk, collect(rel.multiplier) AS multipliers
    WITH atk.name AS pokemon, reduce(total=1.0, m IN multipliers | total * m) AS effectiveness
    WHERE effectiveness > 1.0
    RETURN DISTINCT pokemon
    ORDER BY pokemon
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["pokemon"] for record in result]

def strong_pokemon_against_pokemon(pokemon_name):
    query = """
    MATCH (def:Pokemon {name: $pokemon})-[:HAS_TYPE]->(defType:Type),
          (atk:Pokemon)-[:HAS_TYPE]->(atkType:Type)
    MATCH (atkType)-[rel:EFFECTIVE_AGAINST]->(defType)
    WITH atk, collect(rel.multiplier) AS multipliers
    WITH atk.name AS pokemon, reduce(total=1.0, m IN multipliers | total * m) AS effectiveness
    WHERE effectiveness > 1.0
    RETURN DISTINCT pokemon
    ORDER BY pokemon
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, pokemon=pokemon_name)
        return [record["pokemon"] for record in result]

def types_strong_against(type_name):
    query = """
    MATCH (atk:Type)-[rel:EFFECTIVE_AGAINST]->(def:Type {name: $type})
    WITH atk.name AS type, rel.multiplier AS multiplier
    WHERE multiplier > 1.0
    RETURN DISTINCT type
    ORDER BY type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["type"] for record in result]

def types_weak_against(type_name):
    query = """
    MATCH (atk:Type {name: $type})-[rel:EFFECTIVE_AGAINST]->(def:Type)
    WITH def.name AS type, rel.multiplier AS multiplier
    WHERE multiplier > 1.0
    RETURN DISTINCT type
    ORDER BY type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["type"] for record in result]

def types_resist(type_name):
    query = """
    MATCH (atk:Type {name: $type})-[rel:EFFECTIVE_AGAINST]->(def:Type)
    WITH def.name AS type, rel.multiplier AS multiplier
    WHERE multiplier = 0.0
    RETURN DISTINCT type
    ORDER BY type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, type=type_name)
        return [record["type"] for record in result]

def types_weak_against_pokemon(pokemon_name):
    query = """
    MATCH (p:Pokemon {name: $pokemon})-[:HAS_TYPE]->(defType:Type)
    MATCH (atkType:Type)-[rel:EFFECTIVE_AGAINST]->(defType)
    WITH p, atkType, collect(rel.multiplier) AS multipliers
    WITH atkType, reduce(total = 1.0, m IN multipliers | total * m) AS total_multiplier
    WHERE total_multiplier < 1
    RETURN DISTINCT atkType.name AS type, total_multiplier
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, pokemon=pokemon_name)
        return [record["type"] for record in result]

def types_strong_against_pokemon(pokemon_name):
    query = """
    MATCH (p:Pokemon {name: $pokemon})-[:HAS_TYPE]->(def:Type)
    MATCH (atk:Type)-[rel:EFFECTIVE_AGAINST]->(def)
    WITH atk, collect(rel.multiplier) AS multipliers
    WITH atk, reduce(total=1.0, m IN multipliers | total * m) AS effectiveness
    WHERE effectiveness > 1.0
    RETURN DISTINCT atk.name AS type
    ORDER BY type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, pokemon=pokemon_name)
        return [record["type"] for record in result]

def pokemons_that_learn_move(move_name):
    query = """
    MATCH (p:Pokemon)-[:CAN_USE]->(m:Move {name: $move})
    RETURN DISTINCT p.name AS pokemon
    ORDER BY pokemon
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, move=move_name)
        return [record["pokemon"] for record in result]

def get_pokemon_types(pokemon_name):
    query = """
    MATCH (p:Pokemon {name: $name})-[:HAS_TYPE]->(t:Type)
    RETURN t.name AS type
    ORDER BY type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, name=pokemon_name)
        return [record["type"] for record in result]

def get_move_type(move_name):
    query = """
    MATCH (m:Move {name: $name})-[:IS_TYPE]->(t:Type)
    RETURN t.name AS type
    """
    with driver.session(database="poke-database") as session:
        result = session.run(query, name=move_name)
        record = result.single()
        return record["type"] if record else None
