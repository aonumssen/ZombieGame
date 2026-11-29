"""A deliberately bounded ontology interpreter, not a complete OWL reasoner."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def infer_types(types, ontology):
    result = set(types)
    while True:
        expanded = result | {parent for kind in result for parent in ontology["classes"].get(kind, [])}
        if expanded == result:
            return result
        result = expanded


def check_ontology(ontology):
    errors = []
    classes = ontology.get("classes", {})
    for name, parents in classes.items():
        if any(parent not in classes for parent in parents):
            errors.append(f"O01 unknown superclass of {name}")
        # Explicit cycle check; closure alone terminates even on cyclic input.
        def reaches(node, seen):
            return node == name or (node not in seen and any(reaches(p, seen | {node}) for p in classes.get(node, [])))
        if any(reaches(p, set()) for p in parents):
            errors.append(f"O02 cyclic hierarchy at {name}")
    for pair in ontology.get("disjoint", []):
        if len(pair) != 2 or any(c not in classes for c in pair):
            errors.append("O03 invalid disjointness axiom")
        elif any(set(pair) <= infer_types([c], ontology) for c in classes):
            errors.append(f"O03 unsatisfiable named class under {pair}")
    for name, prop in ontology.get("properties", {}).items():
        if prop.get("domain") not in classes or prop.get("range") not in classes:
            errors.append(f"O04 unknown domain or range for {name}")
    for event, spec in ontology.get("events", {}).items():
        if event not in classes or "Event" not in infer_types([event], ontology):
            errors.append(f"O05 invalid event class {event}")
        if any(c not in classes for c in spec.values()):
            errors.append(f"O05 unknown participant class for {event}")
    for question in ontology.get("competency_questions", []):
        got = question["expected_type"] in infer_types([question["given_type"]], ontology)
        if got != question["answer"]:
            errors.append(f"O06 competency question failed: {question['id']}")
    if ontology.get("campaign", {}).get("max_level") != 10:
        errors.append("O07 this project requires a ten level campaign")
    return errors


def validate_graph(graph, ontology):
    """Closed-world named-instance checks with subclass inference and cardinality."""
    errors, types = [], {}
    for key, node in graph.items():
        declared = node.get("types", [])
        if not declared or any(c not in ontology["classes"] for c in declared):
            errors.append(f"G01 {key}: unknown or missing class")
        types[key] = infer_types(declared, ontology)
        for left, right in ontology["disjoint"]:
            if {left, right} <= types[key]:
                errors.append(f"G02 {key}: disjoint classes {left}, {right}")
    for key, node in graph.items():
        links = node.get("links", {})
        for prop, targets in links.items():
            if prop not in ontology["properties"]:
                errors.append(f"G03 {key}: unknown property {prop}")
                continue
            spec = ontology["properties"][prop]
            if spec["domain"] not in types[key]:
                errors.append(f"G04 {key}: invalid domain for {prop}")
            for target in targets:
                if target not in types or spec["range"] not in types[target]:
                    errors.append(f"G05 {key}: invalid range or missing node {target}")
        for event, participants in ontology["events"].items():
            if event in types[key]:
                for prop, required in participants.items():
                    targets = links.get(prop, [])
                    if len(targets) != 1:
                        errors.append(f"G06 {key}: {prop} requires exactly one participant")
                    elif required not in types.get(targets[0], set()):
                        errors.append(f"G07 {key}: {prop} requires {required}")
    return errors


def to_turtle(ontology):
    lines = ['@prefix z: <https://example.org/zombie#> .',
             '@prefix owl: <http://www.w3.org/2002/07/owl#> .',
             '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .',
             '@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .',
             f'z:Ontology a owl:Ontology ; owl:versionInfo "{ontology["version"]}" .']
    for kind, parents in ontology["classes"].items():
        lines.append(f'z:{kind} a owl:Class .')
        lines.extend(f'z:{kind} rdfs:subClassOf z:{p} .' for p in parents)
    lines.extend(f'z:{a} owl:disjointWith z:{b} .' for a, b in ontology["disjoint"])
    for name, spec in ontology["properties"].items():
        lines.append(f'z:{name} a owl:ObjectProperty ; rdfs:domain z:{spec["domain"]} ; rdfs:range z:{spec["range"]} .')
    for event, participants in ontology["events"].items():
        for prop, kind in participants.items():
            lines.append(f'z:{event} rdfs:subClassOf [ a owl:Restriction ; owl:onProperty z:{prop} ; owl:allValuesFrom z:{kind} ] .')
            lines.append(f'z:{event} rdfs:subClassOf [ a owl:Restriction ; owl:onProperty z:{prop} ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass z:{kind} ] .')
    return "\n".join(lines) + "\n"
