"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_cors import CORS
from utils import APIException, generate_sitemap
from datastructures import FamilyStructure
# from models import Person


app = Flask(__name__)
app.url_map.strict_slashes = False
CORS(app)

# Create the jackson family object
jackson_family = FamilyStructure("Jackson")


# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code


# Generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)


@app.route('/members', methods=['GET', 'POST'])
def handle_members():
    # This is how you can use the Family datastructure by calling its methods
    if request.method == 'GET':
      members = jackson_family.get_all_members()
      return jsonify(members), 200
    
    elif request.method == 'POST':
      data = request.get_json(silent=True)
      if not data:
        return jsonify({'msg': 'Check JSON body'}), 400
      
      new_member = {
        'id': data.get('id'),
        'first_name': data.get('first_name'),
        'age': data.get('age'),
        'lucky_numbers': data.get('lucky_numbers'),
        'last_name': jackson_family.last_name
      }

      if new_member['first_name'] is None or new_member['age'] is None or new_member['lucky_numbers'] is None:
        return jsonify({'msg': 'Fields missing'}), 400
      
      created_member = jackson_family.add_member(new_member)
      return jsonify(created_member), 200
      

@app.route('/members/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
  removed = jackson_family.delete_member(member_id)
  if not removed:
    return jsonify({'msg': 'Member not found'}), 404
  return jsonify({'done': True}), 200


@app.route('/members/<int:member_id>', methods=['GET'])
def get_member(member_id):
  member = jackson_family.get_member(member_id)
  if not member:
    return jsonify({'msg': 'Member not found'}), 404

  return jsonify({
    'id': member['id'],
    'first_name': member['first_name'],
    'age': member['age'],
    'lucky_numbers': member['lucky_numbers'],
  }), 200



# This only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=True)