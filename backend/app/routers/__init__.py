# Re-export all routers as plain APIRouter objects.
# main.py imports these and registers them with app.include_router().
from .auth     import router as auth
from .uploads  import router as uploads
from .comments import router as comments
from .jobs     import router as jobs
from .evaluate import router as evaluate
