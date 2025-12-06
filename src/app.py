"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People , Planet, Favorite
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route("/users", methods=["GET"])
def list_users():
    users = User.query.all()
    return jsonify([u.serialize() for u in users]), 200

@app.route("/users/favorites", methods=["GET"])
def list_user_favorites():
    
    favorites = Favorite.query.filter_by().all()
    return jsonify([f.serialize() for f in favorites]), 200



#people y planets#

@app.route("/people", methods=["GET"])
def list_people():
    people = People.query.all()
    return jsonify([p.serialize() for p in people]), 200

@app.route("/people/<int:people_id>", methods=["GET"])
def get_person(people_id: int):
    person = People.query.get_or_404(people_id)
    return jsonify(person.serialize()), 200

@app.route("/planets", methods=["GET"])
def list_planets():
    planets = Planet.query.all()
    return jsonify([p.serialize() for p in planets]), 200

@app.route("/planets/<int:planet_id>", methods=["GET"])
def get_planet(planet_id: int):
    planet = Planet.query.get_or_404(planet_id)
    return jsonify(planet.serialize()), 200

#favoritos planets post"
@app.route("/favorite/planet/<int:planet_id>", methods=["POST"])
def add_favorite_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({"msg": "Planet not found"}), 404
    fav = Favorite(planet_id=planet_id)
    db.session.add(fav)
    db.session.commit()
    return jsonify(fav.serialize()), 201

#favoritos people post#
@app.route("/favorite/people/<int:people_id>", methods=["POST"])
def add_favorite_people(people_id):
    people = People.query.get(people_id)
    if people is None:
        return jsonify({"msg": "People not found"}), 404
    fav = Favorite(people_id=people_id)
    db.session.add(fav)
    db.session.commit()
    return jsonify(fav.serialize()), 201

#delete favoritos planets#
@app.route("/favorite/planet/<int:planet_id>", methods=["DELETE"])
def delete_favorite_planet(planet_id):
    user_id = 1
    fav = Favorite.query.filter_by(planet_id=planet_id).first()
    if fav is None:
        return jsonify({"msg": "Favorite planet not found"}), 404
    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Favorite planet removed"}), 200
#delete favoritos people#
@app.route("/favorite/people/<int:people_id>", methods=["DELETE"])
def delete_favorite_people(people_id):
    fav = Favorite.query.filter_by(people_id=people_id).first()
    if fav is None:
        return jsonify({"msg": "Favorite people not found"}), 404
    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Favorite people removed"}), 200





# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
