from config import get_db_connection
from datetime import datetime

ALLOWED_STATUSES = ["Open", "Investigating", "Mitigated", "Resolved"]
ALLOWED_SEVERITIES = ["SEV1", "SEV2", "SEV3"]


# -------------------------
# ID GENERATION
# -------------------------
def _generate_incident_code(cursor):
    cursor.execute(
        "SELECT incident_code FROM incidents_p ORDER BY id DESC LIMIT 1"
    )
    result = cursor.fetchone()

    if result:
        last_code = result[0]
        last_number = int(last_code.split("-")[1])
        next_number = last_number + 1
    else:
        next_number = 1

    return f"INC-{next_number:03d}"


# -------------------------
# CREATE INCIDENT
# -------------------------
def create_incident(service, severity, description, status):

    if status not in ALLOWED_STATUSES:
        raise ValueError("Invalid status")

    if severity not in ALLOWED_SEVERITIES:
        raise ValueError("Invalid severity")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        incident_code = _generate_incident_code(cursor)

        query = """
        INSERT INTO incidents_p
        (incident_code, service, severity, description, status, created_at)
        VALUES (%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(query, (
            incident_code,
            service,
            severity,
            description,
            status,
            datetime.now()
        ))

        conn.commit()

    except Exception as e:
        conn.rollback()
        raise e

    finally:
        cursor.close()
        conn.close()


# -------------------------
# LIST INCIDENTS
# -------------------------
def list_incidents(status=None, severity=None):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT incident_code AS id,
               service,
               severity,
               description,
               status,
               created_at
        FROM incidents_p
        WHERE 1=1
    """

    params = []

    if status:
        query += " AND status=%s"
        params.append(status)

    if severity:
        query += " AND severity=%s"
        params.append(severity)

    cursor.execute(query, params)
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results


# -------------------------
# GET INCIDENT
# -------------------------
def get_incident_by_id(incident_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT incident_code AS id,
               service,
               severity,
               description,
               status,
               created_at
        FROM incidents_p
        WHERE incident_code=%s
    """, (incident_id,))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result


# -------------------------
# UPDATE STATUS
# -------------------------
def update_status(incident_id, new_status):

    if new_status not in ALLOWED_STATUSES:
        return False, "Invalid status"

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE incidents_p SET status=%s WHERE incident_code=%s",
        (new_status, incident_id)
    )

    conn.commit()

    updated = cursor.rowcount > 0

    cursor.close()
    conn.close()

    return updated, "Updated" if updated else "Not Found"


# -------------------------
# UPDATE DESCRIPTION
# -------------------------
def update_description(incident_id, new_description):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE incidents_p SET description=%s WHERE incident_code=%s",
        (new_description, incident_id)
    )

    conn.commit()

    success = cursor.rowcount > 0

    cursor.close()
    conn.close()

    return success


# -------------------------
# UPDATE SEVERITY
# -------------------------
def update_severity(incident_id, new_severity):

    if new_severity not in ALLOWED_SEVERITIES:
        return False

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE incidents_p SET severity=%s WHERE incident_code=%s",
        (new_severity, incident_id)
    )

    conn.commit()

    success = cursor.rowcount > 0

    cursor.close()
    conn.close()

    return success


# -------------------------
# DELETE INCIDENT
# -------------------------
def delete_incident(incident_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT status FROM incidents_p WHERE incident_code=%s",
        (incident_id,)
    )

    result = cursor.fetchone()

    if not result:
        cursor.close()
        conn.close()
        return False, "Not found"

    if result["status"] != "Resolved":
        cursor.close()
        conn.close()
        return False, "Only Resolved incidents can be deleted"

    cursor.execute(
        "DELETE FROM incidents_p WHERE incident_code=%s",
        (incident_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return True, "Deleted"