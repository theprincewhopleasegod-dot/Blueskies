from flask import Flask, render_template, request, redirect, url_for, Response, session
import json
import os
from datetime import datetime
import csv
import io

app = Flask(__name__)
app.secret_key = '20042008'  # CHANGE THIS TO SOMETHING SECURE
DATA_FILE = 'attendance.json'
ADMIN_PASSWORD = '10102006'  # CHANGE THIS PASSWORD

def load_records():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_records(records):
    with open(DATA_FILE, 'w') as f:
        json.dump(records, f, indent=2)

@app.route('/')
def index():
    records = load_records()
    return render_template('index.html', records=records)

@app.route('/sign', methods=['POST'])
def sign():
    records = load_records()
    
    new_record = {
        'time': datetime.now().strftime('%H:%M:%S'),
        'empId': request.form['empId'],
        'name': request.form['empName'],
        'shiftLabel': request.form['shiftLabel'],
        'shiftTime': request.form['shiftTime']
    }
    
    records.insert(0, new_record)
    save_records(records)
    return redirect(url_for('index'))

@app.route('/download')
def download_csv():
    records = load_records()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Time', 'Employee ID', 'Name', 'Shift', 'Shift Time'])
    
    for record in records:
        writer.writerow([
            record['time'], 
            record['empId'], 
            record['name'], 
            record['shiftLabel'], 
            record['shiftTime']
        ])
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=blue_skies_attendance.csv'}
    )

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        password = request.form['password']
        if password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin'))
        else:
            return render_template('admin_login.html', error='Wrong password')
    
    if not session.get('admin'):
        return render_template('admin_login.html')
    
    records = load_records()
    return render_template('admin.html', records=records)

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get(`PORT`, 5000))
    app.run(host=`0.0.0`, port=port, debug=False)
    
