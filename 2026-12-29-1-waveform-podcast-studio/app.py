# © Wilmer Prada. All rights reserved.
"""Waveform Podcast Studio - a bilingual Flask podcast website.

Copyright (c) 2026 Wilmer Prada. All rights reserved.
"""
import os
from datetime import datetime
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "waveform-dev-secret-change-me")
LANGUAGES = {"es": "Español", "en": "English"}

TEXT = {
 "es": {"tagline":"Historias que se escuchan. Ideas que resuenan.","nav_home":"Inicio","nav_episodes":"Episodios","nav_hosts":"Presentadores","nav_about":"Nosotros","nav_contact":"Contacto","hero_kicker":"Nuevo episodio cada martes","hero_title":"SUBE EL VOLUMEN DE TUS IDEAS","hero_text":"Conversaciones con creadores, científicos y emprendedores sobre tecnología, cultura y el futuro que estamos construyendo.","listen":"Escuchar ahora","browse":"Ver episodios","latest":"Últimos episodios","featured":"Episodio destacado","all_episodes":"Todos los episodios","search":"Buscar episodios...","minutes":"min","play":"Reproducir","hosts_title":"Las voces detrás del micrófono","about_title":"Un estudio hecho para escuchar","contact_title":"Cuéntanos tu historia","send":"Enviar mensaje","name":"Nombre","email":"Correo electrónico","topic":"Tema","message":"Mensaje","sent":"¡Gracias! Tu mensaje fue recibido. Te responderemos muy pronto.","invalid":"Revisa el formulario: completa todos los campos con un correo válido.","rights":"Todos los derechos reservados.","back":"Volver a episodios","show_notes":"Notas del episodio","guests":"Invitado","no_results":"No encontramos episodios con ese criterio.","stats":[("120+","episodios"),("48","invitados"),("2","idiomas"),("1M+","escuchas")]},
 "en": {"tagline":"Stories you can hear. Ideas that resonate.","nav_home":"Home","nav_episodes":"Episodes","nav_hosts":"Hosts","nav_about":"About","nav_contact":"Contact","hero_kicker":"A new episode every Tuesday","hero_title":"TURN UP THE VOLUME ON YOUR IDEAS","hero_text":"Conversations with creators, scientists and founders about technology, culture and the future we are building.","listen":"Listen now","browse":"Browse episodes","latest":"Latest episodes","featured":"Featured episode","all_episodes":"All episodes","search":"Search episodes...","minutes":"min","play":"Play","hosts_title":"The voices behind the microphone","about_title":"A studio built for listening","contact_title":"Tell us your story","send":"Send message","name":"Name","email":"Email","topic":"Topic","message":"Message","sent":"Thank you! Your message was received. We will reply very soon.","invalid":"Please check the form: complete every field with a valid email.","rights":"All rights reserved.","back":"Back to episodes","show_notes":"Show notes","guests":"Guest","no_results":"No episodes matched your search.","stats":[("120+","episodes"),("48","guests"),("2","languages"),("1M+","plays")]},
}

EPISODES = [
 {"slug":"ai-that-listens","number":128,"duration":42,"date":"2026-12-29","category":"Technology","gradient":"violet","guest":"Dr. Elena Marín","title":{"es":"La IA que aprende a escuchar","en":"The AI That Learns to Listen"},"summary":{"es":"Cómo los modelos de audio entienden tono, emoción y contexto, y qué significa para los creadores.","en":"How audio models understand tone, emotion and context, and what it means for creators."},"notes":{"es":["Del reconocimiento de voz a la comprensión emocional.","Privacidad y consentimiento en datos de audio.","Herramientas abiertas para podcasters."],"en":["From speech recognition to emotional understanding.","Privacy and consent in audio data.","Open tools for podcasters."]}},
 {"slug":"cities-that-sing","number":127,"duration":37,"date":"2026-12-22","category":"Culture","gradient":"coral","guest":"Marco Vidal","title":{"es":"Ciudades que cantan","en":"Cities That Sing"},"summary":{"es":"Un paseo sonoro por Madrid, Ciudad de México y Buenos Aires a través de sus músicos callejeros.","en":"A sonic walk through Madrid, Mexico City and Buenos Aires through their street musicians."},"notes":{"es":["Grabar en exteriores sin perder intimidad.","El mapa sonoro de una ciudad.","Historias detrás de cada esquina."],"en":["Recording outdoors without losing intimacy.","The sound map of a city.","Stories behind every corner."]}},
 {"slug":"founders-at-midnight","number":126,"duration":51,"date":"2026-12-15","category":"Business","gradient":"teal","guest":"Sofía León","title":{"es":"Fundadores a medianoche","en":"Founders at Midnight"},"summary":{"es":"Decisiones difíciles, fracasos útiles y la disciplina silenciosa de construir una empresa.","en":"Hard decisions, useful failures and the quiet discipline of building a company."},"notes":{"es":["Cuándo pivotar y cuándo resistir.","Contratar a las primeras diez personas.","Salud mental del fundador."],"en":["When to pivot and when to hold on.","Hiring the first ten people.","Founder mental health."]}},
 {"slug":"deep-ocean-microphone","number":125,"duration":44,"date":"2026-12-08","category":"Science","gradient":"blue","guest":"Dr. Tomás Rey","title":{"es":"Un micrófono en el océano profundo","en":"A Microphone in the Deep Ocean"},"summary":{"es":"Ballenas, volcanes submarinos y los sonidos que revelan la salud del planeta.","en":"Whales, underwater volcanoes and the sounds that reveal the health of the planet."},"notes":{"es":["Hidrófonos a 4.000 metros.","Lo que canta una ballena azul.","Ruido humano y vida marina."],"en":["Hydrophones at 4,000 metres.","What a blue whale sings.","Human noise and marine life."]}},
 {"slug":"designing-with-sound","number":124,"duration":33,"date":"2026-12-01","category":"Design","gradient":"amber","guest":"Lucía Ferrer","title":{"es":"Diseñar con sonido","en":"Designing with Sound"},"summary":{"es":"Por qué las mejores interfaces también se escuchan: microsonidos, ritmo y memoria.","en":"Why the best interfaces are also heard: micro-sounds, rhythm and memory."},"notes":{"es":["La identidad sonora de una marca.","Accesibilidad auditiva.","Silencio como elemento de diseño."],"en":["A brand's sonic identity.","Audio accessibility.","Silence as a design element."]}},
 {"slug":"python-in-production","number":123,"duration":47,"date":"2026-11-24","category":"Technology","gradient":"green","guest":"Wilmer Prada","title":{"es":"Python en producción, sin miedo","en":"Python in Production, Without Fear"},"summary":{"es":"Flask, pruebas, despliegues y las lecciones de mantener servicios reales con Python.","en":"Flask, testing, deployments and lessons from running real services with Python."},"notes":{"es":["Arquitectura sencilla que escala.","Observabilidad desde el día uno.","Automatizar lo aburrido."],"en":["Simple architecture that scales.","Observability from day one.","Automate the boring parts."]}},
]

HOSTS = [
 {"name":"Valeria Ríos","initials":"VR","gradient":"violet","role":{"es":"Presentadora y productora","en":"Host and producer"},"bio":{"es":"Periodista de audio con diez años contando historias en dos idiomas.","en":"Audio journalist with ten years of storytelling in two languages."}},
 {"name":"Diego Fuentes","initials":"DF","gradient":"coral","role":{"es":"Copresentador","en":"Co-host"},"bio":{"es":"Ingeniero y músico; convierte temas complejos en conversaciones claras.","en":"Engineer and musician who turns complex topics into clear conversations."}},
 {"name":"Amara Chen","initials":"AC","gradient":"teal","role":{"es":"Editora de sonido","en":"Sound editor"},"bio":{"es":"Diseña el paisaje sonoro de cada episodio, del silencio al crescendo.","en":"Designs each episode's soundscape, from silence to crescendo."}},
]

def current_language():
    lang = session.get("lang", "es")
    return lang if lang in LANGUAGES else "es"

@app.context_processor
def inject_globals():
    lang = current_language()
    return {"lang": lang, "t": TEXT[lang], "languages": LANGUAGES, "year": datetime.now().year}

@app.route("/lang/<code>")
def set_language(code):
    if code in LANGUAGES:
        session["lang"] = code
    return redirect(request.referrer or url_for("home"))

@app.route("/")
def home():
    return render_template("index.html", episodes=EPISODES[:3], featured=EPISODES[0])

@app.route("/episodes")
def episodes():
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    lang = current_language()
    results = [e for e in EPISODES if (not category or e["category"] == category) and (not query or query in e["title"][lang].lower() or query in e["summary"][lang].lower() or query in e["guest"].lower())]
    categories = sorted({e["category"] for e in EPISODES})
    return render_template("episodes.html", episodes=results, categories=categories, query=query, category=category)

@app.route("/episodes/<slug>")
def episode_detail(slug):
    episode = next((e for e in EPISODES if e["slug"] == slug), None)
    if episode is None:
        abort(404)
    related = [e for e in EPISODES if e["slug"] != slug][:3]
    return render_template("episode.html", episode=episode, related=related)

@app.route("/hosts")
def hosts():
    return render_template("hosts.html", hosts=HOSTS)

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        lang = current_language()
        if name and "@" in email and "." in email.split("@")[-1] and len(message) >= 10:
            flash(TEXT[lang]["sent"], "success")
            return redirect(url_for("contact"))
        flash(TEXT[lang]["invalid"], "danger")
    return render_template("contact.html")

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
