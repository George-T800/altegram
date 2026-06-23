import sys
print("Debug: Starting run.py")

try:
    from app import create_app, db
    print("Debug: App imported successfully")
except Exception as e:
    print(f"Debug: Error during import: {e}")
    sys.exit(1)

app = create_app()

if __name__ == '__main__':
    print("Debug: Starting Flask app...")
    with app.app_context():
        print("Debug: Creating database tables...")
        db.create_all()
    print("Debug: Running app.run()...")
    app.run(debug=True)