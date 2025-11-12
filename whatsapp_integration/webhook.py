import frappe
import json
from frappe import _

@frappe.whitelist(allow_guest=True)
def whatsapp_webhook():
    """
    Handle WhatsApp Cloud API webhook callbacks
    This endpoint handles both verification (GET) and message receipt (POST)
    """
    try:
        # Get request method
        if frappe.request.method == "GET":
            # Webhook verification
            return verify_webhook()
        elif frappe.request.method == "POST":
            # Process incoming message
            return process_incoming_message()
        else:
            frappe.throw(_("Method not allowed"))
            
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "WhatsApp Webhook Error")
        return {"error": str(e)}

def verify_webhook():
    """
    Verify webhook with Meta/Facebook
    Meta sends: hub.mode, hub.verify_token, hub.challenge
    """
    try:
        # Get query parameters
        mode = frappe.request.args.get("hub.mode")
        token = frappe.request.args.get("hub.verify_token")
        challenge = frappe.request.args.get("hub.challenge")
        
        # Get settings
        settings = frappe.get_single("WhatsApp Settings")
        
        # Check if verification token matches
        if mode == "subscribe" and token == settings.webhook_verify_token:
            frappe.log("WhatsApp webhook verified successfully")
            # Return challenge to verify
            return challenge
        else:
            frappe.log_error("WhatsApp webhook verification failed", "Webhook Verification")
            frappe.throw(_("Verification failed"))
            
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Webhook Verification Error")
        frappe.throw(str(e))

def process_incoming_message():
    """
    Process incoming WhatsApp message
    """
    try:
        # Get request data
        data = json.loads(frappe.request.data)
        
        # Log raw webhook data for debugging
        frappe.log_error(json.dumps(data, indent=2), "WhatsApp Webhook Received")
        
        # Extract message data from webhook payload
        if "entry" in data:
            for entry in data["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            value = change.get("value", {})
                            
                            # Check if it's a message (not status update)
                            if "messages" in value:
                                for message in value["messages"]:
                                    save_incoming_message(message, value)
                            
                            # Handle status updates (delivered, read, etc.)
                            if "statuses" in value:
                                for status in value["statuses"]:
                                    update_message_status(status)
        
        # Return success response to Meta
        return {"status": "success"}
        
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Process Incoming Message Error")
        return {"status": "error", "message": str(e)}

def save_incoming_message(message, value):
    """
    Save incoming message to WhatsApp Incoming Message doctype
    """
    try:
        # Extract contact info
        contacts = value.get("contacts", [{}])[0]
        metadata = value.get("metadata", {})
        
        # Get message type and content
        message_type = message.get("type")
        message_id = message.get("id")
        
        # Check if message already exists
        if frappe.db.exists("WhatsApp Incoming Message", {"message_id": message_id}):
            frappe.log("Message already exists: " + message_id)
            return
        
        # Prepare message data
        msg_data = {
            "doctype": "WhatsApp Incoming Message",
            "message_id": message_id,
            "from": message.get("from"),
            "wa_id": contacts.get("wa_id"),
            "name1": contacts.get("profile", {}).get("name", "Unknown"),
            "timestamp": frappe.utils.get_datetime(int(message.get("timestamp"))),
            "message_type": message_type,
            "status": "New",
            "raw_json": json.dumps(message, indent=2)
        }
        
        # Extract message content based on type
        if message_type == "text":
            msg_data["message_text"] = message.get("text", {}).get("body")
            
        elif message_type == "image":
            image = message.get("image", {})
            msg_data["media_id"] = image.get("id")
            msg_data["media_mime_type"] = image.get("mime_type")
            msg_data["caption"] = image.get("caption", "")
            
        elif message_type == "document":
            document = message.get("document", {})
            msg_data["media_id"] = document.get("id")
            msg_data["media_mime_type"] = document.get("mime_type")
            msg_data["caption"] = document.get("filename", "")
            
        elif message_type == "audio":
            audio = message.get("audio", {})
            msg_data["media_id"] = audio.get("id")
            msg_data["media_mime_type"] = audio.get("mime_type")
            
        elif message_type == "video":
            video = message.get("video", {})
            msg_data["media_id"] = video.get("id")
            msg_data["media_mime_type"] = video.get("mime_type")
            msg_data["caption"] = video.get("caption", "")
            
        elif message_type == "location":
            location = message.get("location", {})
            msg_data["message_text"] = f"Location: {location.get('latitude')}, {location.get('longitude')}"
            
        elif message_type in ["button", "interactive"]:
            # Handle button/interactive responses
            if message_type == "button":
                button = message.get("button", {})
                msg_data["message_text"] = f"Button Response: {button.get('text')}"
            else:
                interactive = message.get("interactive", {})
                msg_data["message_text"] = f"Interactive Response: {json.dumps(interactive)}"
        
        # Create document
        doc = frappe.get_doc(msg_data)
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        
        frappe.log(f"Incoming message saved: {message_id}")
        
        # Trigger any custom processing
        process_message_content(doc)
        
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"Save Incoming Message Error - {message_id}")

def update_message_status(status):
    """
    Update status of sent messages (delivered, read, failed)
    """
    try:
        message_id = status.get("id")
        status_value = status.get("status")
        
        # Find the outgoing message
        if frappe.db.exists("WhatsApp Message", {"message_id": message_id}):
            doc = frappe.get_doc("WhatsApp Message", {"message_id": message_id})
            
            # Update status based on webhook status
            if status_value == "delivered":
                doc.add_comment("Comment", f"Message delivered at {frappe.utils.now()}")
            elif status_value == "read":
                doc.add_comment("Comment", f"Message read at {frappe.utils.now()}")
            elif status_value == "failed":
                error = status.get("errors", [{}])[0]
                doc.status = "Failed"
                doc.error_message = error.get("message", "Unknown error")
                doc.save(ignore_permissions=True)
            
            frappe.db.commit()
            
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"Update Message Status Error - {message_id}")

def process_message_content(doc):
    """
    Optional: Add custom logic to process incoming messages
    For example: auto-reply, create leads, tickets, etc.
    """
    try:
        # Example: Auto-reply to specific keywords
        if doc.message_type == "text" and doc.message_text:
            message_lower = doc.message_text.lower()
            
            # Auto-reply logic (customize as needed)
            if "help" in message_lower or "support" in message_lower:
                # Send auto-reply
                frappe.enqueue(
                    "whatsapp_integration.api.send_text_message",
                    recipient=doc.from_number,
                    message_body="Thank you for contacting us. Our support team will get back to you shortly."
                )
                doc.reply_sent = 1
                doc.save(ignore_permissions=True)
                
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Process Message Content Error")