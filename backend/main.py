from firebase_functions import https_fn
from firebase_admin import initialize_app
import firebase_admin

# In the cloud, Firebase Functions automatically provides credentials.
# We initialize it here before the Flask app so config.py skips manual initialization.
if not firebase_admin._apps:
    initialize_app()

from app import create_app

flask_app = create_app()

@https_fn.on_request(max_instances=1, memory=256)
def api(req: https_fn.Request) -> https_fn.Response:
    """Entry point for Firebase Functions to parse requests through Flask."""
    with flask_app.request_context(req.environ):
        return flask_app.full_dispatch_request()
