#Feedback collector application
from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Create Flask application
app = Flask(__name__)

# Setup MySQL database connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:kavya2006@localhost/feedback_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define Feedback database model
class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)  # Unique ID for each feedback
    rating = db.Column(db.Integer, nullable=False) # Rating (1-5 stars)
    comment = db.Column(db.Text, nullable=False)   # Comment text
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)  # Time of submission

# Create database tables
def init_db():
    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created successfully!")
        except Exception as e:
            print(f"❌ Error creating tables: {e}")

# Route 1: Show feedback form (Homepage)
@app.route('/')
def form():
    return render_template('form.html')

# Route 2: Show dashboard with all feedback
@app.route('/dashboard')
def dashboard():
    feedbacks = Feedback.query.order_by(Feedback.timestamp.desc()).all()
    return render_template('dashboard.html', feedbacks=feedbacks)

# Route 3: API to submit new feedback
@app.route('/api/feedback', methods=['POST'])
def add_feedback():
    # Get data from form
    data = request.json
    rating = data.get('rating')
    comment = data.get('comment')
    
    # Validate input
    if not rating or not comment:
        return jsonify({'error': 'Rating and comment are required'}), 400
    
    # Save to database
    feedback = Feedback(rating=rating, comment=comment)
    db.session.add(feedback)
    db.session.commit()
    
    return jsonify({'message': 'Thanks for your feedback!'}), 201

# Route 4: API to delete feedback
@app.route('/api/feedback/<int:feedback_id>', methods=['DELETE'])
def delete_feedback(feedback_id):
    feedback = Feedback.query.get_or_404(feedback_id)
    db.session.delete(feedback)
    db.session.commit()
    return jsonify({'message': 'Feedback deleted'}), 200

# Add this route for testing
@app.route('/test')
def test_connection():
    try:
        db.session.execute('SELECT 1')
        return 'Database connection successful!'
    except Exception as e:
        return f'Database error: {str(e)}'

# Start the application
if __name__ == '__main__':
    init_db()  # Create database tables
    app.run(debug=True)  # Start development server
