# import frappe
# import requests
# import json
# from frappe import _

# @frappe.whitelist()
# def send_whatsapp_message(recipient, message_type, template_name=None, template_language="en_US", message_body=None, doc_name=None):
#     """
#     Send WhatsApp message via Cloud API
#     """
#     try:
#         # Get WhatsApp Settings
#         settings = frappe.get_single("WhatsApp Settings")
        
#         if not settings.enabled:
#             frappe.throw(_("WhatsApp Integration is disabled"))
        
#         if not settings.access_token or not settings.phone_number_id:
#             frappe.throw(_("WhatsApp Settings are not configured properly"))
        
#         # Prepare API URL
#         url = f"https://graph.facebook.com/{settings.api_version}/{settings.phone_number_id}/messages"
        
#         # Prepare headers
#         headers = {
#             "Authorization": f"Bearer {settings.access_token}",
#             "Content-Type": "application/json"
#         }
        
#         # Prepare payload based on message type
#         if message_type == "Template":
#             if not template_name:
#                 frappe.throw(_("Template name is required"))
#             payload = {
#                 "messaging_product": "whatsapp",
#                 "to": recipient,
#                 "type": "template",
#                 "template": {
#                     "name": template_name,
#                     "language": {
#                         "code": template_language
#                     }
#                 }
#             }
#         elif message_type == "Text":
#             if not message_body:
#                 frappe.throw(_("Message body is required"))
#             payload = {
#                 "messaging_product": "whatsapp",
#                 "to": recipient,
#                 "type": "text",
#                 "text": {
#                     "body": message_body
#                 }
#             }
#         else:
#             frappe.throw(_("Invalid message type"))
        
#         # Send request
#         response = requests.post(url, headers=headers, json=payload, timeout=30)
#         response_data = response.json()
        
#         # Extract message ID from response
#         message_id = None
#         wa_id = None
#         if response.status_code == 200 and "messages" in response_data:
#             message_id = response_data["messages"][0].get("id")
#             if "contacts" in response_data:
#                 wa_id = response_data["contacts"][0].get("wa_id")
        
#         # Update WhatsApp Message document if doc_name provided
#         if doc_name:
#             doc = frappe.get_doc("WhatsApp Message", doc_name)
#             if response.status_code == 200:
#                 doc.status = "Sent"
#                 doc.message_id = message_id
#                 doc.wa_id = wa_id
#                 doc.sent_at = frappe.utils.now()
#             else:
#                 doc.status = "Failed"
#                 doc.error_message = response_data.get("error", {}).get("message", "Unknown error")
            
#             doc.response = json.dumps(response_data, indent=2)
#             doc.save(ignore_permissions=True)
        
#         if response.status_code == 200:
#             return {
#                 "success": True,
#                 "message": "Message sent successfully",
#                 "message_id": message_id,
#                 "wa_id": wa_id,
#                 "response": response_data
#             }
#         else:
#             error_message = response_data.get("error", {}).get("message", "Unknown error")
#             return {
#                 "success": False,
#                 "message": f"Failed to send message: {error_message}",
#                 "response": response_data
#             }
            
#     except requests.exceptions.RequestException as e:
#         frappe.log_error(frappe.get_traceback(), "WhatsApp API Request Error")
#         return {
#             "success": False,
#             "message": f"API Request Error: {str(e)}",
#             "response": None
#         }
#     except Exception as e:
#         frappe.log_error(frappe.get_traceback(), "WhatsApp Message Error")
#         return {
#             "success": False,
#             "message": str(e),
#             "response": None
#         }

# @frappe.whitelist()
# def send_text_message(recipient, message_body):
#     """
#     Quick method to send text message
#     """
#     return send_whatsapp_message(
#         recipient=recipient,
#         message_type="Text",
#         message_body=message_body
#     )

# @frappe.whitelist()
# def send_template_message(recipient, template_name, template_language="en_US"):
#     """
#     Quick method to send template message
#     """
#     return send_whatsapp_message(
#         recipient=recipient,
#         message_type="Template",
#         template_name=template_name,
#         template_language=template_language
#     )

# @frappe.whitelist()
# def test_connection():
#     """
#     Test WhatsApp API connection
#     """
#     try:
#         settings = frappe.get_single("WhatsApp Settings")
        
#         if not settings.access_token or not settings.phone_number_id:
#             return {
#                 "success": False,
#                 "message": "Settings not configured"
#             }
        
#         url = f"https://graph.facebook.com/{settings.api_version}/{settings.phone_number_id}"
#         headers = {
#             "Authorization": f"Bearer {settings.access_token}"
#         }
        
#         response = requests.get(url, headers=headers, timeout=10)
        
#         if response.status_code == 200:
#             data = response.json()
#             return {
#                 "success": True,
#                 "message": "Connection successful",
#                 "data": data
#             }
#         else:
#             return {
#                 "success": False,
#                 "message": f"Connection failed: {response.text}"
#             }
            
#     except Exception as e:
#         frappe.log_error(frappe.get_traceback(), "WhatsApp Connection Test Error")
#         return {
#             "success": False,
#             "message": str(e)
#         }

# @frappe.whitelist()
# def get_message_status(message_id):
#     """
#     Get status of a sent message
#     """
#     try:
#         settings = frappe.get_single("WhatsApp Settings")
        
#         url = f"https://graph.facebook.com/{settings.api_version}/{message_id}"
#         headers = {
#             "Authorization": f"Bearer {settings.access_token}"
#         }
        
#         response = requests.get(url, headers=headers, timeout=10)
        
#         if response.status_code == 200:
#             return {
#                 "success": True,
#                 "data": response.json()
#             }
#         else:
#             return {
#                 "success": False,
#                 "message": response.text
#             }
            
#     except Exception as e:
#         return {
#             "success": False,
#             "message": str(e)
#         }





# above code is working for receiving massages






import frappe
import requests
import json
from frappe import _

@frappe.whitelist()
def send_whatsapp_message(recipient, message_type, template_name=None, template_language="en_US", message_body=None, doc_name=None):
    """
    Send WhatsApp message via Cloud API
    """
    try:
        # Get WhatsApp Settings
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            frappe.throw(_("WhatsApp Integration is disabled"))
        
        if not settings.access_token or not settings.phone_number_id:
            frappe.throw(_("WhatsApp Settings are not configured properly"))
        
        # Prepare API URL
        url = f"https://graph.facebook.com/{settings.api_version}/{settings.phone_number_id}/messages"
        
        # Prepare headers
        headers = {
            "Authorization": f"Bearer {settings.access_token}",
            "Content-Type": "application/json"
        }
        
        # Prepare payload based on message type
        if message_type == "Template":
            if not template_name:
                frappe.throw(_("Template name is required"))
            payload = {
                "messaging_product": "whatsapp",
                "to": recipient,
                "type": "template",
                "template": {
                    "name": template_name,
                    "language": {
                        "code": template_language
                    }
                }
            }
        elif message_type == "Text":
            if not message_body:
                frappe.throw(_("Message body is required"))
            payload = {
                "messaging_product": "whatsapp",
                "to": recipient,
                "type": "text",
                "text": {
                    "body": message_body
                }
            }
        else:
            frappe.throw(_("Invalid message type"))
        
        # Send request
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response_data = response.json()
        
        # Extract message ID from response
        message_id = None
        wa_id = None
        if response.status_code == 200 and "messages" in response_data:
            message_id = response_data["messages"][0].get("id")
            if "contacts" in response_data:
                wa_id = response_data["contacts"][0].get("wa_id")
        
        # Update WhatsApp Message document if doc_name provided
        if doc_name:
            doc = frappe.get_doc("WhatsApp Message", doc_name)
            if response.status_code == 200:
                doc.status = "Sent"
                doc.message_id = message_id
                doc.wa_id = wa_id
                doc.sent_at = frappe.utils.now()
            else:
                doc.status = "Failed"
                doc.error_message = response_data.get("error", {}).get("message", "Unknown error")
            
            doc.response = json.dumps(response_data, indent=2)
            doc.save(ignore_permissions=True)
        
        if response.status_code == 200:
            return {
                "success": True,
                "message": "Message sent successfully",
                "message_id": message_id,
                "wa_id": wa_id,
                "response": response_data
            }
        else:
            error_message = response_data.get("error", {}).get("message", "Unknown error")
            return {
                "success": False,
                "message": f"Failed to send message: {error_message}",
                "response": response_data
            }
            
    except requests.exceptions.RequestException as e:
        frappe.log_error(frappe.get_traceback(), "WhatsApp API Request Error")
        return {
            "success": False,
            "message": f"API Request Error: {str(e)}",
            "response": None
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "WhatsApp Message Error")
        return {
            "success": False,
            "message": str(e),
            "response": None
        }

@frappe.whitelist()
def send_text_message(recipient, message_body):
    """
    Quick method to send text message
    """
    return send_whatsapp_message(
        recipient=recipient,
        message_type="Text",
        message_body=message_body
    )

@frappe.whitelist()
def send_template_message(recipient, template_name, template_language="en_US"):
    """
    Quick method to send template message
    """
    return send_whatsapp_message(
        recipient=recipient,
        message_type="Template",
        template_name=template_name,
        template_language=template_language
    )

@frappe.whitelist()
def test_connection():
    """
    Test WhatsApp API connection
    """
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.access_token or not settings.phone_number_id:
            return {
                "success": False,
                "message": "Settings not configured"
            }
        
        url = f"https://graph.facebook.com/{settings.api_version}/{settings.phone_number_id}"
        headers = {
            "Authorization": f"Bearer {settings.access_token}"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "message": "Connection successful",
                "data": data
            }
        else:
            return {
                "success": False,
                "message": f"Connection failed: {response.text}"
            }
            
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "WhatsApp Connection Test Error")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def get_message_status(message_id):
    """
    Get status of a sent message
    """
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        url = f"https://graph.facebook.com/{settings.api_version}/{message_id}"
        headers = {
            "Authorization": f"Bearer {settings.access_token}"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }
        else:
            return {
                "success": False,
                "message": response.text
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }




# ... (keep all your existing functions: send_whatsapp_message, send_text_message, etc.)

@frappe.whitelist()
def get_webhook_url():
    """
    Generate webhook URL for WhatsApp Settings
    """
    site_url = frappe.utils.get_url()
    webhook_path = "/api/method/whatsapp_integration.webhook.whatsapp_webhook"
    return site_url + webhook_path

@frappe.whitelist()
def download_media(media_id):
    """
    Download media from WhatsApp Cloud API
    """
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        # Get media URL
        url = f"https://graph.facebook.com/{settings.api_version}/{media_id}"
        headers = {
            "Authorization": f"Bearer {settings.access_token}"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            media_data = response.json()
            media_url = media_data.get("url")
            
            # Download the actual media file
            media_response = requests.get(
                media_url, 
                headers=headers, 
                timeout=30
            )
            
            if media_response.status_code == 200:
                return {
                    "success": True,
                    "data": media_response.content,
                    "mime_type": media_data.get("mime_type")
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to download media"
                }
        else:
            return {
                "success": False,
                "message": response.text
            }
            
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Download Media Error")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def mark_message_as_read(message_id):
    """
    Mark a message as read in WhatsApp
    """
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        url = f"https://graph.facebook.com/{settings.api_version}/{settings.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {settings.access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            return {
                "success": True,
                "message": "Message marked as read"
            }
        else:
            return {
                "success": False,
                "message": response.text
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }