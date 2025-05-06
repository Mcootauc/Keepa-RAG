from flask import Flask, request, jsonify
from flask_cors import CORS  # Import Flask-CORS
import os
from services.keepa.keepa_query_service import answer_question, set_db_path  # Import the function we'll create

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Set the correct database path relative to the backend directory (project root)
backend_root = os.path.dirname(os.path.abspath(__file__))  # This is the backend directory
db_path = os.path.join(backend_root, 'data/keepa_database.db')
set_db_path(db_path)  # Set the DB path before using the service

@app.route('/answer', methods=['POST'])
def get_answer():
    """
    Endpoint that receives a question in JSON format and returns the answer
    using the answer_question function from the existing module.
    
    Expected JSON format:
    {
        "question": "Your question here"
    }
    """
    try:
        # Get the JSON data from the request
        data = request.get_json()
        
        # Check if question is provided
        if 'question' not in data:
            return jsonify({"error": "No question provided"}), 400
        
        # Get the question from the request
        question = data['question']
        
        # Get the answer using the existing answer_question function
        answer = answer_question(question)
        
        # Return the answer as JSON
        return jsonify(answer)  # Return the full answer object
    
    except Exception as e:
        # Handle any errors
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)