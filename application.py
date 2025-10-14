from app import app

# Elastic Beanstalk busca 'application' como punto de entrada
application = app

if __name__ == "__main__":
    application.run()