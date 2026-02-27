from dotenv import load_dotenv
import os
from flask import Flask, render_template, request, redirect, url_for, flash

from db_operations import (
    create_incident,
    list_incidents,
    get_incident_by_id,
    update_status,
    update_description,
    update_severity,
    delete_incident
)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        operation = request.form.get('operation')

        if operation == 'create':
            return redirect(url_for('create_page'))

        elif operation in ['view', 'update', 'delete']:
            return redirect(url_for('search', operation=operation))

        return "Invalid Option", 400

    return render_template('index.html')


@app.route('/create', methods=['GET', 'POST'])
def create_page():
    if request.method == 'POST':
        try:
            create_incident(
                request.form.get('service'),
                request.form.get('severity'),
                request.form.get('description'),
                request.form.get('status')
            )

            flash("Incident created successfully.")
            return redirect(url_for('index'))

        except Exception as e:
            return f"Error: {str(e)}", 500

    return render_template('create.html')


@app.route('/search/<operation>', methods=['GET', 'POST'])
def search(operation):

    if operation not in ['view', 'update', 'delete']:
        return "Invalid operation", 400

    if request.method == 'POST':
        iid = request.form.get('iid')
        return redirect(url_for(operation, iid=iid))

    return render_template('search.html', operation=operation)


@app.route('/view/<iid>')
def view(iid):
    incident = get_incident_by_id(iid)
    if not incident:
        return "Incident not found", 404
    return render_template('view.html', incident=incident)


@app.route('/update/<iid>', methods=['GET', 'POST'])
def update(iid):

    incident = get_incident_by_id(iid)
    if not incident:
        return "Incident not found", 404

    if request.method == 'POST':
        field = request.form.get('field')
        value = request.form.get('value')

        if field == 'status':
            update_status(iid, value)
        elif field == 'description':
            update_description(iid, value)
        elif field == 'severity':
            update_severity(iid, value)

        flash("Incident updated successfully.")
        return redirect(url_for('index'))

    return render_template('update.html', incident=incident)


@app.route('/delete/<iid>', methods=['GET', 'POST'])
def delete(iid):

    incident = get_incident_by_id(iid)
    if not incident:
        return "Incident not found", 404

    if request.method == 'POST':
        delete_incident(iid)
        flash("Incident deleted successfully.")
        return redirect(url_for('index'))

    return render_template('delete.html', incident=incident)


@app.route('/list')
def list_all():
    incidents = list_incidents()
    return render_template('list.html', incidents=incidents)


if __name__ == '__main__':
    port = int(os.getenv("FLASK_PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)