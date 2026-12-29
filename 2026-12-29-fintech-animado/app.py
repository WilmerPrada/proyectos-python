"""Velora - fictional animated fintech design. © 2026 Wilmer Prada. All rights reserved."""
from flask import Flask, render_template, request
app = Flask(__name__)
FEATURES=[
 {"icon":"◈","title":"Multi-currency accounts","es":"Cuentas multidivisa","text":"Hold, convert and spend in 30+ currencies from one balance.","text_es":"Guarda, convierte y gasta en más de 30 divisas desde un solo saldo."},
 {"icon":"⚡","title":"Instant transfers","es":"Transferencias instantáneas","text":"Send money to friends in seconds, day or night.","text_es":"Envía dinero a amigos en segundos, de día o de noche."},
 {"icon":"▣","title":"Smart cards","es":"Tarjetas inteligentes","text":"Freeze, limit and track every card from the app.","text_es":"Congela, limita y sigue cada tarjeta desde la app."},
 {"icon":"◎","title":"Savings vaults","es":"Huchas de ahorro","text":"Round up purchases and grow goals automatically.","text_es":"Redondea compras y haz crecer tus metas automáticamente."},
 {"icon":"⬢","title":"Budget insights","es":"Análisis de presupuesto","text":"Clear charts show where your money really goes.","text_es":"Gráficos claros muestran a dónde va tu dinero."},
 {"icon":"⬡","title":"Travel mode","es":"Modo viaje","text":"Fair exchange rates and travel cover in one tap.","text_es":"Cambio justo y cobertura de viaje en un toque."},
]
PLANS=[
 {"name":"Starter","price":0,"tag":"For everyday money","features":["Multi-currency account","Virtual card","Instant Velora-to-Velora transfers","Basic budget insights"]},
 {"name":"Plus","price":7.99,"tag":"For frequent travellers","features":["Everything in Starter","Fee-free exchanges up to €3,000/month","Travel cover","Priority support","Savings vaults with goals"]},
 {"name":"Metal","price":14.99,"tag":"For power users","features":["Everything in Plus","Unlimited fee-free exchanges","Airport lounge passes","Premium metal card","Advanced analytics"]},
]
@app.route("/")
def index(): return render_template("index.html",features=FEATURES,plans=PLANS)
@app.route("/features")
def features(): return render_template("features.html",features=FEATURES)
@app.route("/pricing")
def pricing(): return render_template("pricing.html",plans=PLANS)
@app.route("/about")
def about(): return render_template("about.html")
@app.route("/design")
def design(): return render_template("design.html")
@app.route("/contact",methods=["GET","POST"])
def contact():
    sent=False; error=None; name=""
    if request.method=="POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip(); msg=request.form.get("message","").strip()
        if not name or "@" not in email or len(msg)<10: error="Please complete your name, a valid email and a message of at least 10 characters."
        else: sent=True
    return render_template("contact.html",sent=sent,error=error,name=name)
@app.errorhandler(404)
def not_found(e): return render_template("404.html"),404
if __name__=="__main__": app.run(debug=True)
