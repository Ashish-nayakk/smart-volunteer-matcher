from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, add_volunteer, add_campaign, get_all_volunteers, get_all_campaigns, get_matches_for_volunteer, get_match_stats, get_volunteer_by_id
from matcher import compute_matches_for_all

app = Flask(__name__)
app.secret_key = 'nayepankh-secret-key'

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register_volunteer', methods=['POST'])
def register_volunteer():
    name = request.form['name']
    skills = request.form['skills']
    interests = request.form['interests']
    location = request.form['location']
    availability = request.form['availability']
    
    volunteer_id = add_volunteer(name, skills, interests, location, availability)
    flash(f'Volunteer registered successfully! Your ID is {volunteer_id}', 'success')
    return redirect(url_for('home'))

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        required_skills = request.form['required_skills']
        category = request.form['category']
        location = request.form['location']
        date = request.form['date']
        
        add_campaign(title, description, required_skills, category, location, date)
        flash('Campaign created successfully!', 'success')
        return redirect(url_for('admin'))
    
    return render_template('admin.html')

@app.route('/matches', methods=['GET', 'POST'])
def matches():
    if request.method == 'POST':
        volunteer_id = int(request.form['volunteer_id'])
        compute_matches_for_all()
        matches = get_matches_for_volunteer(volunteer_id)
        volunteer = get_volunteer_by_id(volunteer_id)
        return render_template('matches.html', matches=matches, volunteer=volunteer)
    
    return render_template('matches.html', matches=None, volunteer=None)

@app.route('/dashboard/<int:volunteer_id>')
def volunteer_dashboard(volunteer_id):
    volunteer = get_volunteer_by_id(volunteer_id)
    if not volunteer:
        flash('Volunteer not found', 'error')
        return redirect(url_for('matches'))
    compute_matches_for_all()
    matches = get_matches_for_volunteer(volunteer_id)
    return render_template('volunteer_dashboard.html', volunteer=volunteer, matches=matches)

@app.route('/analytics')
def analytics():
    stats = get_match_stats()
    return render_template('analytics.html', stats=stats)

if __name__ == '__main__':
    app.run(debug=True)