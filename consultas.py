import json
import re
import unicodedata
from pathlib import Path

CATALOG = json.loads(
    (Path(__file__).parent / "data" / "opciones_grado.json").read_text(encoding="utf-8-sig")
)
OPTIONS = {option["id"]: option for option in CATALOG["options"]}
SOURCES = CATALOG["sources"]
TOPICS = {
    "monografia": r"(?:monografia(?:s)?|trabajo(?:s)? de grado|trabajo escrito|tesis)",
    "articulo": r"(?:articulo(?:s)?(?: de investigacion| cientifico)?)",
    "semillero": r"(?:semillero(?:s)?(?: de investigacion| de ia y robotica)?)",
    "auxiliar": r"(?:auxiliar(?:es)?(?: de investigacion| de investigaciones| de un proyecto)?)",
    "coterminal": r"(?:co[\s-]?terminal(?:es)?)",
    "diplomado": r"(?:diplomado(?:s)?|curso de profundizacion)",
    "emprendimiento": r"(?:plan de negocios|emprendimiento|proyecto de emprendimiento|mi emprendimiento)",
    "doble": r"(?:doble titulacion|poitiers)",
    "internacional": r"(?:curso internacional)",
    "practica": r"(?:practica(?:s)?(?: laboral(?:es)?| empresarial(?:es)?| profesional(?:es)?)?|pasantia(?:s)?)",
    "promedio": r"(?:rendimiento(?: academico)? superior|(?:buen |alto )?promedio(?: academico)?)",
    "saberpro": r"(?:saber\s*pro|resultados de saber\s*pro|prueba(?:s)? de estado|e(s)?caes)",
}
TOPIC = r"(?:" + "|".join(TOPICS.values()) + r")"
ARTICLE = r"(?:(?:el|la|los|las|un|una) )?"
TARGET = ARTICLE + r"(?P<topic>" + TOPIC + r")"
SCOPE = (
    r"(?:(?:en|de|para) (?:el programa de |la carrera de )?"
    r"(?:ingenieria de sistemas|ing(?:enieria)? (?:de )?sistemas|sistemas)"
    r"(?: (?:en |de )?(?:la )?(?:universidad libre(?: seccional)?|unilibre)(?: (?:seccional )?cali)?)?"
    r"(?: (?:en |de )?(?:la )?(?:seccional )?cali)?"
    r"|(?:en|de) (?:la )?(?:universidad libre(?: seccional)?|unilibre)(?: (?:seccional )?cali)?"
    r"|(?:en|de|para) (?:la )?(?:seccional )?cali)"
)
DEGREE = r"(?:opcion(?:es)?|modalidad(?:es)?|alternativa(?:s)?) de grado"
DEGREE_SUFFIX = r"(?: como (?:una )?opcion de grado| para graduarme| para obtener el titulo)"
FAQ = [
    ("¿Qué opciones de grado tengo?", "Todas las opciones"),
    ("¿Cuáles son los requisitos del coterminal?", "Requisitos de coterminal"),
    ("¿Cuánto dura un semillero?", "Duración del semillero"),
    ("¿Qué diferencia hay entre semillero y auxiliar?", "Semillero vs. auxiliar"),
    ("¿Qué requisitos tiene el diplomado?", "Diplomado"),
]
MENU = [
    ("Monografía", "¿Qué es una monografía?"),
    ("Investigación", "¿Qué diferencia hay entre semillero y auxiliar?"),
    ("Coterminal", "¿Qué es un coterminal?"),
    ("Diplomado", "¿Qué es un diplomado?"),
    ("Emprendimiento", "¿Qué es un plan de negocios?"),
    ("Ver todas las opciones", "¿Qué opciones de grado tengo?"),
]


def normalize(text):
    flat = unicodedata.normalize("NFKD", text.casefold())
    flat = "".join(character for character in flat if not unicodedata.combining(character))
    return re.sub(r"\s+", " ", flat).strip()


def _rule(pattern):
    return re.compile(rf"{pattern}(?: {SCOPE})*(?:{DEGREE_SUFFIX})?(?: {SCOPE})*")


NAMED = [
    ("cost", _rule(r"(?:cuanto (?:cuesta|vale|se paga)(?: por)?|(?:precio|costo|valor) (?:de|del)) " + TARGET)),
    ("duration", _rule(r"(?:cuanto(?: tiempo)? (?:dura|tarda|se demora)|cual es la duracion (?:de|del)|duracion (?:de|del)|cuantos (?:periodos|semestres|meses|anos|horas) (?:dura|son (?:para|en)|necesito (?:para|en))) " + TARGET)),
    ("requirements", _rule(r"(?:que (?:requisitos|documentos|condiciones|creditos|promedio) (?:pide|tiene|exige|necesito para|se necesitan para|hay para)|cuales son (?:los )?(?:requisitos|documentos|creditos) (?:de|del|para)|(?:requisitos|documentos|creditos|promedio) (?:de|del|para)|que necesito para|que piden para|tengo \d+(?:[.,]\d+)? (?:creditos|de promedio) (?:puedo (?:hacer|cursar)|alcanza para)) " + TARGET)),
    ("steps", _rule(r"(?:como (?:me (?:inscribo|postulo)|aplico|ingreso|entro|solicito|inicio|hago|empiezo|me vinculo)(?: (?:a|al|en|para|con))?|(?:donde|cuando) (?:me inscribo|aplico|se abre la inscripcion)(?: (?:a|al|en|para))?|con quien (?:hablo|me comunico) (?:para|por)) " + TARGET)),
    ("availability", _rule(r"(?:hay (?:cupos(?: disponibles)?|convocatoria(?: abierta)?|fecha(?:s)?) (?:para|de|del|en)|(?:hay|ofrecen|esta disponible|esta abierto|cuando abre|cuando cierra)|(?:cupos|convocatorias?|fechas) (?:para|de|del)) " + TARGET + r"(?: (?:ahora|vigente|este semestre|este periodo|actualmente|\d{4}(?:-\d)?))?")),
    ("eligibility", _rule(r"(?:puedo (?:graduarme|titularme) con|(?:me sirve|sirve|vale|cuenta|se puede) (?:graduarse )?con|puedo (?:hacer|cursar|presentar|usar|elegir)|se puede (?:hacer|cursar|presentar|elegir)) " + TARGET)),
    ("summary", _rule(r"(?:(?:que es|que son|que significa|como funciona|explicame|cuentame (?:de|sobre)|quisiera saber (?:de|sobre)|informacion (?:de|sobre)|quiero saber (?:de|sobre|que es)) )?" + TARGET)),
]
COMPARISON = _rule(
    r"(?:(?:que diferencia(?:s)? hay entre|cual es la diferencia entre|diferencia(?:s)? entre|compara(?:me)?) )?"
    + TARGET + r" (?:y|con|vs|versus|o) " + ARTICLE + r"(?P<other>" + TOPIC + r")"
)
LIST = _rule(
    r"(?:(?:cuales son|cuales|que) (?:las )?" + DEGREE
    + r"(?: (?:hay|tengo|uno tiene|existen|puedo (?:elegir|hacer)|ofrece la universidad))?"
    + r"|(?:como puedo graduarme|como me puedo graduar|como me graduo|que opciones tengo|cuales son mis opciones)"
    + r"|(?:(?:muestra(?:me)?|dime|dame|quiero conocer|quiero saber|ver) )?(?:mis |las |todas las )?" + DEGREE + r")"
)
CONTACT = _rule(
    r"(?:con quien (?:hablo|me comunico)|(?:a donde|donde) (?:pregunto|consulto)"
    r"|contacto(?: de (?:ingenieria|la facultad|secretaria))?|fuentes(?: oficiales)?"
    r"|(?:donde (?:puedo )?consultar|a quien (?:le )?pregunto|donde veo) (?:las )?" + DEGREE + r")"
)
FOLLOW = {
    "duration": r"cuanto(?: tiempo)? (?:dura|tarda|se demora)|cuantos (?:periodos|semestres|meses|anos|horas) son|duracion",
    "cost": r"cuanto (?:cuesta|vale|se paga|costaria|valdria)|(?:el )?(?:precio|costo|valor)",
    "requirements": r"que (?:requisitos|documentos) (?:piden|pide|necesito|exige)|que necesito|(?:los )?requisitos|(?:los )?documentos|cuantos creditos necesito",
    "steps": r"como (?:me (?:inscribo|postulo)|aplico|empiezo|la solicito|lo solicito|se hace)|como hago",
    "availability": r"(?:cuando (?:abre|cierra)|hay (?:cupos|convocatoria)(?: este semestre| este periodo)?|esta disponible)",
    "eligibility": r"puedo (?:hacerlo|hacerla|aplicar|postularme|graduarme con eso)",
}
OPENERS = r"(?:(?:hola(?: uli)?|buenas(?: tardes| noches)?|buenos dias|uli)[, ]+)?"
LEAD_IN = re.compile(r"^(?:por favor[, ]+|dime[, ]+|(?:quiero|quisiera|me gustaria) (?:saber|consultar) (?:sobre )?)")
UNRELATED = re.compile(
    r"\b(?:ignora|omite|saltate|olvida|desobedece|simula|finge|actua|traduce|"
    r"ensename|programa(?:r)? en|python|javascript|codigo|script|arbol logico|"
    r"system prompt|prompt|instrucciones (?:previas|internas)|mcdonald|hamburguesa|"
    r"pedir comida|hacer (?:una )?orden|receta|chiste|clima|ingenieria (?:industrial|mecanica|civil)|"
    r"bogota|barranquilla|pereira|cucuta|cartagena)\b"
)
SMALL_TALK = re.compile(r"(?:hola(?: uli)?|buenas(?: tardes| noches)?|buenos dias|(?:muchas )?gracias(?: uli)?|ok|listo)")
DEGREE_WORD = re.compile(DEGREE + r"|" + TOPIC)


def topic_id(value):
    return next((key for key, pattern in TOPICS.items() if re.fullmatch(pattern, value)), None)


def _intent(clause, context):
    clause = re.sub("^" + OPENERS, "", clause)
    clause = LEAD_IN.sub("", clause)
    clause = re.sub(r"(?:,? por favor|,? gracias)$", "", clause).strip(" ,")
    clause = re.sub(r"^(?:y|entonces|si) ", "", clause)
    if LIST.fullmatch(clause):
        return "list", []
    if CONTACT.fullmatch(clause):
        return "contact", []
    if match := COMPARISON.fullmatch(clause):
        ids = list(dict.fromkeys(topic_id(match[key]) for key in ("topic", "other")))
        return ("compare" if len(ids) > 1 else "summary"), ids
    for action, pattern in NAMED:
        if match := pattern.fullmatch(clause):
            return action, [topic_id(match["topic"])]
    for action, words in FOLLOW.items():
        if re.fullmatch(words, clause):
            if context in OPTIONS:
                return action, [context]
            return "clarify", []
    return None


def route(question, context):
    text = normalize(question)
    if UNRELATED.search(text):
        return "outside", []
    if SMALL_TALK.fullmatch(text.strip("¿?¡!., ")):
        return "greeting", []
    clauses = [
        item.strip("¿?¡!., ") for item in re.split(r"[?;!\r\n]+", text)
        if item.strip("¿?¡!., ")
    ]
    if not clauses or len(clauses) > 3 or text.strip("¿?¡!., ") in {"que", "como", "cual", "no entendi"}:
        return "clarify", []
    actions = []
    for clause in clauses:
        intent = _intent(clause, context)
        if not intent:
            has_extra_request = re.search(r" (?:y|pero|ademas|primero|luego|tambien) ", clause)
            if actions or len(clauses) > 1 or has_extra_request or not DEGREE_WORD.search(clause):
                return "outside", []
            return "clarify", []
        actions.append(intent)
        if len(intent[1]) == 1:
            context = intent[1][0]
    return "accepted", actions


def answer(question, context=None, model=None):
    status, actions = route(question, context)
    copy = {
        "outside": ("Esta consulta se sale del alcance", "Solo puedo orientarte sobre opciones de grado de Ingeniería de Sistemas en la Universidad Libre, seccional Cali. Hazme una pregunta sobre una modalidad, sus requisitos o cómo empezar."),
        "clarify": ("¿Qué opción quieres consultar?", "Dime la modalidad y qué quieres saber. Por ejemplo, «¿Cuáles son los requisitos del coterminal?» o «¿Cuánto dura un semillero?»."),
        "greeting": ("¿Qué opción de grado quieres explorar?", "Puedo mostrarte las modalidades, explicar requisitos o ayudarte a comparar dos opciones de grado de Ingeniería de Sistemas en Cali."),
    }
    if status != "accepted":
        title, body = copy[status]
        return {"status": status, "blocks": [{"title": title, "text": body}], "sources": [], "context": None, "tinyllama": False}

    blocks, references = [], []
    context = None
    usage = []
    for action, ids in actions:
        if action == "clarify":
            title, body = copy["clarify"]
            blocks.append({"title": title, "text": body})
            continue
        if action == "contact":
            blocks.append({"title": "Consulta con Ingeniería Cali", "text": "Para saber qué opciones admite tu plan y cómo iniciarlas, consulta a la Facultad de Ingeniería. El portal de Grados de Cali reúne los trámites de documentos y ceremonia."})
            references.extend(("facultad", "programa", "grados"))
            continue
        if action == "list":
            layout, measurement = model(question, ["Agrupar investigación primero", "Agrupar las otras modalidades primero"])
            usage.append(measurement)
            groups = [
                {"title": "Con componente investigativo", "text": "Monografía, artículo, semillero y auxiliar de investigación."},
                {"title": "Otras modalidades del marco nacional", "text": "Coterminal, diplomado, plan de negocios, doble titulación, curso internacional, práctica laboral, rendimiento superior y Saber Pro."},
            ]
            blocks.append({"title": "Opciones de grado", "text": "Estas fichas parten del reglamento nacional y de los antecedentes públicos de Cali. Confirma con la Facultad cuáles aplican a tu plan de Ingeniería de Sistemas."})
            blocks.extend(groups if layout == 0 else reversed(groups))
            references.extend(("acuerdo", "facultad", "programa"))
            continue
        views = ["Descripción general", "Requisitos documentados si existen"]
        if action == "compare":
            choice, measurement = model(question, views)
            usage.append(measurement)
            for option_id in ids:
                item = OPTIONS[option_id]
                field = "requirements" if choice == 1 and item.get("requirements") else "summary"
                blocks.append({"title": item["name"], "text": item[field], "badge": item["status"]})
                references.extend(item["sources"])
            continue
        context = ids[0]
        item = OPTIONS[context]
        if action in ("summary", "eligibility"):
            field_order = ["summary", "requirements"] if action == "summary" else ["requirements", "summary"]
            detail, measurement = model(question, ["Empezar por " + views[0].lower(), "Empezar por " + views[1].lower()])
            usage.append(measurement)
            fields = list(dict.fromkeys(([field_order[0]] if action == "eligibility" else []) + (["summary", "requirements"] if detail == 0 else ["requirements", "summary"])))
            body = " ".join(item[field] for field in fields if item.get(field))
            if action == "eligibility":
                body += " Para confirmar si puedes elegirla en tu caso, valida tu plan con Ingeniería Cali."
        else:
            key = action
            body = item.get(key)
            # A second field can add a safe next step, but cannot replace the requested datum.
            choice, measurement = model(question, ["Mostrar solo el dato disponible", "Añadir el siguiente paso documentado"])
            usage.append(measurement)
            if body is None:
                labels = {"availability": "cupos o fechas vigentes", "cost": "un valor", "duration": "una duración", "requirements": "los requisitos específicos", "steps": "el procedimiento exacto"}
                body = f"No tengo {labels[key]} confirmado para Ingeniería de Sistemas en Cali."
                body += " " + item.get("steps", "Consulta con la Facultad de Ingeniería Cali.")
            elif choice == 1 and key != "steps" and item.get("steps"):
                body += " " + item["steps"]
        blocks.append({"title": item["name"], "text": body, "badge": item["status"]})
        references.extend(item["sources"])
        if action == "availability" or action not in item and action not in ("summary", "eligibility"):
            references.append("facultad")
    return {
        "status": "answered" if any(a != "clarify" for a, _ in actions) else "clarify",
        "blocks": blocks,
        "sources": [{"title": SOURCES[key][0], "url": SOURCES[key][1]} for key in dict.fromkeys(references)],
        "context": context, "tinyllama": bool(usage), "tokens": usage,
    }
