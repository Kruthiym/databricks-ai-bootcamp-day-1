from flask import Flask, jsonify, render_template, request

import lakebase


app = Flask(__name__)


VALID_STATUSES = {
    "open",
    "in_progress",
    "resolved",
}


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")


# ============================================================
# GET ALL TICKETS
# ============================================================

@app.route("/api/tickets", methods=["GET"])
def get_tickets():

    try:
        tickets = lakebase.run_query(
            """
            SELECT
                ticket_id,
                title,
                status,
                created_by,
                created_at
            FROM tickets
            ORDER BY created_at DESC
            """
        )

        return jsonify(tickets)

    except Exception as e:

        print(f"Error getting tickets: {e}")

        return jsonify({
            "error": "Failed to retrieve tickets"
        }), 500


# ============================================================
# GET ONE TICKET + ITS MESSAGES
# ============================================================

@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):

    try:

        ticket = lakebase.run_query_one(
            """
            SELECT
                ticket_id,
                title,
                status,
                created_by,
                created_at
            FROM tickets
            WHERE ticket_id = %s
            """,
            (ticket_id,)
        )

        if ticket is None:

            return jsonify({
                "error": "Ticket not found"
            }), 404


        messages = lakebase.run_query(
            """
            SELECT
                message_id,
                ticket_id,
                message_text,
                author,
                created_at
            FROM ticket_messages
            WHERE ticket_id = %s
            ORDER BY created_at ASC
            """,
            (ticket_id,)
        )


        return jsonify({
            "ticket": ticket,
            "messages": messages
        })


    except Exception as e:

        print(f"Error getting ticket: {e}")

        return jsonify({
            "error": "Failed to retrieve ticket"
        }), 500


# ============================================================
# CREATE NEW TICKET
# ============================================================

@app.route("/api/tickets", methods=["POST"])
def create_ticket():

    try:

        data = request.get_json(silent=True) or {}

        title = (data.get("title") or "").strip()
        created_by = (data.get("created_by") or "").strip()


        if not title:

            return jsonify({
                "error": "Title is required"
            }), 400


        if not created_by:

            return jsonify({
                "error": "Created by is required"
            }), 400


        rows = lakebase.run_write(
            """
            INSERT INTO tickets (
                title,
                status,
                created_by
            )
            VALUES (
                %s,
                'open',
                %s
            )
            RETURNING
                ticket_id,
                title,
                status,
                created_by,
                created_at
            """,
            (
                title,
                created_by
            )
        )


        return jsonify(rows[0]), 201


    except Exception as e:

        print(f"Error creating ticket: {e}")

        return jsonify({
            "error": "Failed to create ticket"
        }), 500


# ============================================================
# ADD MESSAGE TO TICKET
# ============================================================

@app.route(
    "/api/tickets/<int:ticket_id>/messages",
    methods=["POST"]
)
def add_message(ticket_id):

    try:

        # Verify that the ticket exists.
        ticket = lakebase.run_query_one(
            """
            SELECT ticket_id
            FROM tickets
            WHERE ticket_id = %s
            """,
            (ticket_id,)
        )


        if ticket is None:

            return jsonify({
                "error": "Ticket not found"
            }), 404


        data = request.get_json(silent=True) or {}

        message_text = (
            data.get("message_text") or ""
        ).strip()

        author = (
            data.get("author") or ""
        ).strip()


        if not message_text:

            return jsonify({
                "error": "Message text is required"
            }), 400


        if not author:

            return jsonify({
                "error": "Author is required"
            }), 400


        rows = lakebase.run_write(
            """
            INSERT INTO ticket_messages (
                ticket_id,
                message_text,
                author
            )
            VALUES (
                %s,
                %s,
                %s
            )
            RETURNING
                message_id,
                ticket_id,
                message_text,
                author,
                created_at
            """,
            (
                ticket_id,
                message_text,
                author
            )
        )


        return jsonify(rows[0]), 201


    except Exception as e:

        print(f"Error adding message: {e}")

        return jsonify({
            "error": "Failed to add message"
        }), 500


# ============================================================
# UPDATE TICKET STATUS
# ============================================================

@app.route(
    "/api/tickets/<int:ticket_id>/status",
    methods=["PATCH"]
)
def update_ticket_status(ticket_id):

    try:

        data = request.get_json(silent=True) or {}

        status = (
            data.get("status") or ""
        ).strip()


        if status not in VALID_STATUSES:

            return jsonify({
                "error": (
                    "Invalid status. "
                    "Allowed values: "
                    "open, in_progress, resolved"
                )
            }), 400


        rows = lakebase.run_write(
            """
            UPDATE tickets
            SET status = %s
            WHERE ticket_id = %s
            RETURNING
                ticket_id,
                title,
                status,
                created_by,
                created_at
            """,
            (
                status,
                ticket_id
            )
        )


        if not rows:

            return jsonify({
                "error": "Ticket not found"
            }), 404


        return jsonify(rows[0])


    except Exception as e:

        print(f"Error updating ticket status: {e}")

        return jsonify({
            "error": "Failed to update ticket status"
        }), 500


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health", methods=["GET"])
def health():

    try:

        result = lakebase.run_query_one(
            """
            SELECT
                current_database() AS database_name,
                current_user AS database_user
            """
        )


        return jsonify({
            "status": "ok",
            "database": result["database_name"],
            "user": result["database_user"]
        })


    except Exception as e:

        print(f"Health check failed: {e}")

        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    import os

    port = int(
        os.environ.get("PORT", "8000")
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )