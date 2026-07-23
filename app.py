# ============================================================
# OAD-AEP YAOUNDE - Outil d'Aide à la Décision
# Version PORTABLE - SQLite + PyInstaller
# Auteur: Atangana Nkolo Joseph Jordan
# ENSPY - Université de Yaoundé I
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
import bcrypt
import secrets
import os
import sys
import socket
from dotenv import load_dotenv
import numpy as np

# ============================================================
# FONCTION POUR OBTENIR LE CHEMIN CORRECT (PyInstaller)
# ============================================================

def resource_path(relative_path):
    """Obtenir le chemin absolu du fichier, compatible PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

load_dotenv()

# ============================================================
# CONFIGURATION DE L'APPLICATION
# ============================================================

app = Flask(__name__,
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))

app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(16))

# Désactiver le cache des templates
app.config['TEMPLATES_AUTO_RELOAD'] = True

# ============================================================
# CONFIGURATION DE LA LANGUE (SIMPLIFIÉE)
# ============================================================

# Dictionnaire de traductions SIMPLE
TEXTS = {
    'fr': {
        'title': 'Tableau de bord',
        'logout': 'Déconnexion',
        'welcome': 'Bienvenue',
        'new': 'Nouvelle analyse',
        'new_desc': 'Lancer une analyse AHP',
        'start': 'Commencer →',
        'results': 'Résultats',
        'results_desc': 'Consulter les résultats',
        'view': 'Voir →',
        'mapping': 'Cartographie',
        'mapping_desc': 'Visualiser les infrastructures',
        'explore': 'Explorer →',
        'pdf': 'Rapport PDF',
        'pdf_desc': 'Générer un rapport',
        'generate': 'Générer →',
        'compare': 'Comparaison',
        'compare_desc': 'Comparer les solutions',
        'compare_btn': 'Comparer →',
        'history': 'Historique',
        'history_desc': 'Consulter l\'historique',
        'stats1': 'Analyses effectuées',
        'stats2': 'Solutions comparées',
        'stats3': 'Projets en cours',
        'stats4': 'Rapports générés',
        'nav1': 'Tableau de bord',
        'nav2': 'Cartographie',
        'nav3': 'Analyses',
        'nav4': 'Rapports'
    },
    'en': {
        'title': 'Dashboard',
        'logout': 'Logout',
        'welcome': 'Welcome',
        'new': 'New Analysis',
        'new_desc': 'Launch AHP analysis',
        'start': 'Start →',
        'results': 'Results',
        'results_desc': 'View results',
        'view': 'View →',
        'mapping': 'Mapping',
        'mapping_desc': 'View infrastructure',
        'explore': 'Explore →',
        'pdf': 'PDF Report',
        'pdf_desc': 'Generate a report',
        'generate': 'Generate →',
        'compare': 'Comparison',
        'compare_desc': 'Compare solutions',
        'compare_btn': 'Compare →',
        'history': 'History',
        'history_desc': 'View history',
        'stats1': 'Analyses performed',
        'stats2': 'Solutions compared',
        'stats3': 'Ongoing projects',
        'stats4': 'Reports generated',
        'nav1': 'Dashboard',
        'nav2': 'Mapping',
        'nav3': 'Analyses',
        'nav4': 'Reports'
    }
}

# ============================================================
# BASE DE DONNÉES SQLITE (AUTONOME - PAS BESOIN DE POSTGRESQL)
# ============================================================

# Créer le dossier instance s'il n'existe pas
instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
if not os.path.exists(instance_path):
    os.makedirs(instance_path)

# Utiliser SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(instance_path, "oad_aep.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# =============================================
# ANTI-CACHE POUR LE NAVIGATEUR
# =============================================

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response


# =============================================
# FONCTION POUR L'ADRESSE IP
# =============================================

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "192.168.1.x"


# =============================================
# MODÈLES DE LA BASE DE DONNÉES
# =============================================

class Utilisateur(db.Model):
    __tablename__ = 'utilisateurs'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    telephone = db.Column(db.String(20))
    mot_de_passe = db.Column(db.String(255), nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def verifier_mot_de_passe(self, mot_de_passe):
        return bcrypt.checkpw(mot_de_passe.encode('utf-8'), self.mot_de_passe.encode('utf-8'))


class Forage(db.Model):
    __tablename__ = 'forages'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    code = db.Column(db.String(50), unique=True)
    arrondissement = db.Column(db.String(100))
    quartier = db.Column(db.String(100))
    coord_x = db.Column(db.Float)
    coord_y = db.Column(db.Float)
    profondeur = db.Column(db.Float)
    debit = db.Column(db.Float)
    qualite_eau = db.Column(db.String(50))
    etat = db.Column(db.String(50))
    population_desservie = db.Column(db.Integer)


class Critere(db.Model):
    __tablename__ = 'criteres'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    unite = db.Column(db.String(50))


class Alternative(db.Model):
    __tablename__ = 'alternatives'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(50))


class AnalyseAHP(db.Model):
    __tablename__ = 'analyses_ahp'
    id = db.Column(db.Integer, primary_key=True)
    nom_projet = db.Column(db.String(200), nullable=False)
    arrondissement = db.Column(db.String(100))
    quartier = db.Column(db.String(100))
    population = db.Column(db.Integer)
    annee = db.Column(db.Integer)
    score_camwater = db.Column(db.Float)
    score_autonome = db.Column(db.Float)
    score_hybride = db.Column(db.Float)
    resultat = db.Column(db.String(100))
    date_etude = db.Column(db.DateTime, default=datetime.utcnow)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateurs.id'))


class ForageProjet(db.Model):
    __tablename__ = 'forages_projet'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer)
    localite = db.Column(db.String(255))
    arrondissement = db.Column(db.String(50))
    latitude = db.Column(db.String(30))
    longitude = db.Column(db.String(30))
    altitude = db.Column(db.String(20))
    date_foration = db.Column(db.Date)
    profondeur = db.Column(db.Numeric(6, 2))
    socle = db.Column(db.Numeric(6, 2))
    niveau_static = db.Column(db.Numeric(6, 2))
    debit = db.Column(db.Numeric(6, 2))
    cote = db.Column(db.Numeric(6, 2))
    source_donnee = db.Column(db.Text)

    def to_dict(self):
        return {
            'id': self.id,
            'numero': self.numero,
            'localite': self.localite,
            'arrondissement': self.arrondissement,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'altitude': self.altitude,
            'date_foration': self.date_foration.strftime('%Y-%m-%d') if self.date_foration else None,
            'profondeur': float(self.profondeur) if self.profondeur else None,
            'socle': float(self.socle) if self.socle else None,
            'niveau_static': float(self.niveau_static) if self.niveau_static else None,
            'debit': float(self.debit) if self.debit else None,
            'cote': float(self.cote) if self.cote else None
        }


class BacheProjet(db.Model):
    __tablename__ = 'baches_projet'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(10))
    arrondissement = db.Column(db.String(50))
    localite = db.Column(db.String(255))
    coord_x = db.Column(db.String(30))
    coord_y = db.Column(db.String(30))
    source_donnee = db.Column(db.Text)

    def to_dict(self):
        return {
            'id': self.id,
            'numero': self.numero,
            'arrondissement': self.arrondissement,
            'localite': self.localite,
            'coord_x': self.coord_x,
            'coord_y': self.coord_y
        }


class StationPompage(db.Model):
    __tablename__ = 'stations_pompage'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    code = db.Column(db.String(50), unique=True)
    arrondissement = db.Column(db.String(100))
    quartier = db.Column(db.String(100))
    coord_x = db.Column(db.Float)
    coord_y = db.Column(db.Float)
    puissance = db.Column(db.Float)
    debit = db.Column(db.Float)
    etat = db.Column(db.String(50))


class Parametre(db.Model):
    __tablename__ = 'parametres'
    id = db.Column(db.Integer, primary_key=True)
    cle = db.Column(db.String(100), unique=True, nullable=False)
    valeur = db.Column(db.Text)
    description = db.Column(db.Text)


# =============================================
# CALCUL AHP
# =============================================

class CalculAHP:
    def __init__(self, matrice, noms_criteres=None):
        self.matrice = np.array(matrice, dtype=float)
        self.n = len(self.matrice)
        self.noms_criteres = noms_criteres or [f'Critère {i+1}' for i in range(self.n)]
        self.poids = None
        self.lambda_max = None
        self.ic = None
        self.rc = None
        self.est_acceptable = False

    def executer_analyse(self):
        somme_colonnes = np.sum(self.matrice, axis=0)
        matrice_norm = self.matrice / somme_colonnes
        self.poids = np.mean(matrice_norm, axis=1)
        produit = np.dot(self.matrice, self.poids)
        rapport = produit / self.poids
        self.lambda_max = np.mean(rapport)
        self.ic = (self.lambda_max - self.n) / (self.n - 1)
        ri = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
        self.rc = self.ic / ri.get(self.n, 1.49)
        self.est_acceptable = self.rc < 0.10
        return {
            'poids': self.poids.tolist(),
            'noms_criteres': self.noms_criteres,
            'lambda_max': round(self.lambda_max, 4),
            'ic': round(self.ic, 4),
            'rc': round(self.rc, 4),
            'est_acceptable': self.est_acceptable
        }


# =============================================
# CREATION DES TABLES
# =============================================

with app.app_context():
    try:
        db.create_all()
        print("✅ Tables vérifiées/créées avec succès !")
        print(f"✅ Base de données : {os.path.join(instance_path, 'oad_aep.db')}")
    except Exception as e:
        print(f"❌ Erreur: {e}")


# =============================================
# DÉCORATEUR DE PROTECTION
# =============================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("⚠️ Veuillez vous connecter.", "warning")
            return redirect(url_for("connexion"))
        return f(*args, **kwargs)
    return decorated_function


# =============================================
# ROUTES PRINCIPALES
# =============================================

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("accueil"))

@app.route("/accueil")
def accueil():
    return render_template("index.html")

@app.route("/login")
def login():
    return render_template("connexion.html")

@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        identifiant = request.form.get("identifiant")
        password = request.form.get("password")

        # Recherche par email ou téléphone
        utilisateur = Utilisateur.query.filter_by(email=identifiant).first()
        if not utilisateur:
            utilisateur = Utilisateur.query.filter_by(telephone=identifiant).first()

        if utilisateur and utilisateur.verifier_mot_de_passe(password):
            session["user_id"] = utilisateur.id
            session["user_email"] = utilisateur.email
            session["user_nom"] = f"{utilisateur.prenom} {utilisateur.nom}"
            flash(f"✅ Bienvenue {session['user_nom']} !", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("❌ Identifiant ou mot de passe incorrect.", "danger")

    return render_template("connexion.html")

@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        nom = request.form.get("nom")
        prenom = request.form.get("prenom")
        email = request.form.get("email")
        telephone = request.form.get("telephone")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        # Vérifications
        if not nom or not prenom or not email or not password:
            flash("❌ Tous les champs obligatoires doivent être remplis.", "danger")
            return render_template("inscription.html")

        if password != confirm_password:
            flash("❌ Les mots de passe ne correspondent pas.", "danger")
            return render_template("inscription.html")

        if len(password) < 6:
            flash("❌ Le mot de passe doit contenir au moins 6 caractères.", "danger")
            return render_template("inscription.html")

        # Vérifier si l'email existe déjà
        if Utilisateur.query.filter_by(email=email).first():
            flash("❌ Cet email est déjà utilisé.", "danger")
            return render_template("inscription.html")

        # Hasher le mot de passe
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Créer l'utilisateur (sans rôle)
        nouvel_utilisateur = Utilisateur(
            nom=nom,
            prenom=prenom,
            email=email,
            telephone=telephone,
            mot_de_passe=hashed
        )

        try:
            db.session.add(nouvel_utilisateur)
            db.session.commit()
            flash("✅ Inscription réussie ! Connectez-vous maintenant.", "success")
            return redirect(url_for("connexion"))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Erreur lors de l'inscription : {str(e)}", "danger")

    return render_template("inscription.html")

@app.route("/dashboard")
@login_required
def dashboard():
    utilisateur = Utilisateur.query.get(session.get("user_id"))
    
    if not utilisateur:
        flash("❌ Utilisateur non trouvé.", "danger")
        return redirect(url_for("deconnexion"))
    
    # Récupérer la langue (par défaut français)
    langue = session.get('langue', 'fr')
    t = TEXTS.get(langue, TEXTS['fr'])
    
    user_nom = f"{utilisateur.prenom} {utilisateur.nom}"
    user_email = utilisateur.email
    user_telephone = utilisateur.telephone or "Non renseigné"
    
    # Générer les boutons avec la bonne langue
    buttons = f"""
    <div class="card"><div class="icon">📋</div><h3>{t['new']}</h3><p>{t['new_desc']}</p><a href="#" class="link">{t['start']}</a></div>
    <div class="card"><div class="icon">📊</div><h3>{t['results']}</h3><p>{t['results_desc']}</p><a href="#" class="link">{t['view']}</a></div>
    <div class="card"><div class="icon">🗺️</div><h3>{t['mapping']}</h3><p>{t['mapping_desc']}</p><a href="#" class="link">{t['explore']}</a></div>
    <div class="card"><div class="icon">📄</div><h3>{t['pdf']}</h3><p>{t['pdf_desc']}</p><a href="#" class="link">{t['generate']}</a></div>
    <div class="card"><div class="icon">📈</div><h3>{t['compare']}</h3><p>{t['compare_desc']}</p><a href="#" class="link">{t['compare_btn']}</a></div>
    <div class="card"><div class="icon">📋</div><h3>{t['history']}</h3><p>{t['history_desc']}</p><a href="#" class="link">{t['view']}</a></div>
    """
    
    # Statistiques traduites
    stats = [
        {'number': '12', 'label': t['stats1']},
        {'number': '3', 'label': t['stats2']},
        {'number': '8', 'label': t['stats3']},
        {'number': '5', 'label': t['stats4']}
    ]
    
    return render_template("dashboard.html",
                         nom=user_nom,
                         email=user_email,
                         telephone=user_telephone,
                         buttons=buttons,
                         stats=stats,
                         t=t,
                         langue=langue)    

@app.route("/deconnexion")
def deconnexion():
    session.clear()
    flash("👋 Déconnecté.", "info")
    return redirect(url_for("connexion"))

@app.route('/set_lang/<langue>')
def set_lang(langue):
    if langue in ['fr', 'en']:
        session['langue'] = langue
    return redirect(request.referrer or url_for('dashboard'))

# =============================================
# ROUTES API
# =============================================

@app.route("/api/ahp/calculer", methods=["POST"])
def calculer_ahp():
    try:
        data = request.get_json()
        matrice = data.get('matrice')
        noms_criteres = data.get('noms_criteres', [])
        if not matrice:
            return jsonify({'error': 'Matrice non fournie'}), 400
        analyse = CalculAHP(matrice, noms_criteres)
        resultat = analyse.executer_analyse()
        return jsonify({'success': True, 'resultat': resultat})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/forages')
def api_forages():
    try:
        forages = ForageProjet.query.order_by(ForageProjet.numero).all()
        return jsonify([f.to_dict() for f in forages])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/baches')
def api_baches():
    try:
        baches = BacheProjet.query.order_by(BacheProjet.numero).all()
        return jsonify([b.to_dict() for b in baches])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stations')
def api_stations():
    try:
        stations = StationPompage.query.all()
        return jsonify([{
            'id': s.id,
            'nom': s.nom,
            'code': s.code,
            'arrondissement': s.arrondissement,
            'quartier': s.quartier,
            'coord_x': s.coord_x,
            'coord_y': s.coord_y,
            'puissance': float(s.puissance) if s.puissance else None,
            'debit': float(s.debit) if s.debit else None,
            'etat': s.etat
        } for s in stations])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/forages')
def api_stats_forages():
    try:
        from sqlalchemy import func
        total = ForageProjet.query.count()
        prof_moyenne = db.session.query(func.avg(ForageProjet.profondeur)).scalar()
        debit_moyen = db.session.query(func.avg(ForageProjet.debit)).scalar()
        return jsonify({
            'total': total,
            'profondeur_moyenne': float(prof_moyenne) if prof_moyenne else 0,
            'debit_moyen': float(debit_moyen) if debit_moyen else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/baches')
def api_stats_baches():
    try:
        total = BacheProjet.query.count()
        arrondissements = db.session.query(BacheProjet.arrondissement).distinct().count()
        return jsonify({'total': total, 'arrondissements': arrondissements})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/arrondissements')
def api_stats_arrondissements():
    try:
        from sqlalchemy import func
        results = db.session.query(
            ForageProjet.arrondissement,
            func.count(ForageProjet.id).label('nombre'),
            func.avg(ForageProjet.profondeur).label('prof_moyenne'),
            func.avg(ForageProjet.debit).label('debit_moyen')
        ).group_by(ForageProjet.arrondissement).all()
        return jsonify([{
            'arrondissement': r.arrondissement,
            'nombre': r.nombre,
            'profondeur_moyenne': float(r.prof_moyenne) if r.prof_moyenne else 0,
            'debit_moyen': float(r.debit_moyen) if r.debit_moyen else 0
        } for r in results])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/global')
def api_stats_global():
    try:
        return jsonify({
            'forages': ForageProjet.query.count(),
            'baches': BacheProjet.query.count(),
            'stations': StationPompage.query.count(),
            'analyses': AnalyseAHP.query.count(),
            'utilisateurs': Utilisateur.query.count()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/utilisateurs')
@login_required
def api_utilisateurs():
    try:
        users = Utilisateur.query.all()
        return jsonify([{
            'id': u.id,
            'nom': u.nom,
            'prenom': u.prenom,
            'email': u.email,
            'telephone': u.telephone,
            'date_creation': u.date_creation.strftime('%d/%m/%Y') if u.date_creation else None
        } for u in users])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard')
def api_dashboard():
    try:
        from sqlalchemy import func
        total_forages = ForageProjet.query.count()
        total_baches = BacheProjet.query.count()
        prof_moyenne = db.session.query(func.avg(ForageProjet.profondeur)).scalar()
        debit_moyen = db.session.query(func.avg(ForageProjet.debit)).scalar()
        derniers_forages = ForageProjet.query.filter(
            ForageProjet.profondeur.isnot(None)
        ).order_by(ForageProjet.numero.desc()).limit(10).all()
        forages_par_arrond = db.session.query(
            ForageProjet.arrondissement,
            func.count(ForageProjet.id).label('nombre')
        ).group_by(ForageProjet.arrondissement).all()
        return jsonify({
            'statistiques': {
                'total_forages': total_forages,
                'total_baches': total_baches,
                'profondeur_moyenne': float(prof_moyenne) if prof_moyenne else 0,
                'debit_moyen': float(debit_moyen) if debit_moyen else 0
            },
            'derniers_forages': [f.to_dict() for f in derniers_forages],
            'forages_par_arrondissement': [{
                'arrondissement': r.arrondissement,
                'nombre': r.nombre
            } for r in forages_par_arrond]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =============================================
# GESTIONNAIRES D'ERREURS
# =============================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


# =============================================
# LANCEMENT DE L'APPLICATION
# =============================================

if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 50)
    print("🚀 OAD-AEP YAOUNDÉ - Démarrage")
    print("=" * 50)
    print(f"📍 Adresse locale  : http://127.0.0.1:5000")
    print(f"📍 Adresse réseau  : http://{local_ip}:5000")
    print("📁 Base de données : SQLite (portable)")
    print("🔄 Mode debug      : ON")
    print("⚠️  Appuyez sur CTRL+C pour arrêter")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5000)