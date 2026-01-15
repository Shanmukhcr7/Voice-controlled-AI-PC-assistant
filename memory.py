current_context = {
    "active_app": None
}

def set_active_app(app):
    current_context["active_app"] = app

def get_active_app():
    return current_context["active_app"]
