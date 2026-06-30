from app import create_app
from flask import send_from_directory
import os

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

from flask import send_from_directory

@app.route('/media/<filename>')
def media(filename):
    return send_from_directory(
        os.path.join(app.root_path, 'media'),
        filename
    )