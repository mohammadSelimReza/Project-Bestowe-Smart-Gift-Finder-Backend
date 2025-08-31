# Bestowe — Smart Gift Finder API

Welcome to **Bestowe**, the backend API powering a thoughtful and personalized gifting experience. Bestowe helps users find the perfect gifts by analyzing preferences and choices with the help of AI — so you never have to worry about picking the wrong present again.

---

## About Bestowe

Choosing a meaningful gift can be challenging. Bestowe’s AI-driven recommendations take the guesswork out of gift shopping by matching products to the recipient’s tastes and preferences. Whether you want to select a gift yourself, pool funds with friends or family, or buy from external stores, Bestowe provides a seamless backend API to support these features.

---

## Features

- 🔐 **User Authentication**  
  Secure signup, login, and user management endpoints.

- 🎯 **Personalized Gift Recommendations**  
  AI-powered suggestions based on recipient preferences and user inputs.

- 🤝 **Collaborative Gifting**  
  Enable multiple users to contribute money towards a chosen gift.

- 🛒 **External Purchase Integration**  
  Facilitate gift purchases through trusted third-party stores.

---

## Technology Stack

- Python 3.11  
- Django 5.2
- Django REST Framework  
- Simple JWT Authentication  
- AI recommendation engine (custom or integrated service)  
- PostgreSQL (or your preferred relational database)  

---

## Getting Started

### Prerequisites

- Python 3.11+  
- pip  
- Virtualenv (recommended)  
- PostgreSQL or another database  

### Installation

1. Clone the repository  

   ```bash
   git clone https://github.com/yourusername/bestowe-backend.git
   cd bestowe-backend
    ```

2. Create and activate a virtual environment

    ```bash
    python -m venv env
    source env/bin/activate  # On Windows: env\Scripts\activate
    ```
3. Install dependencies

   ```bash
   pip install -r requirements.txt
    ```
4. Configure your database settings in settings.py or via environment variables.
5. Apply migrations:

    ```bash
    python manage.py migrate

    ```
6. Run the development server

    ```bash
    python manage.py runserver
    ```

# API Documentation

Swagger/OpenAPI documentation is available at:

    http://127.0.0.1:8000/

# Contribution
Contributions and suggestions are welcome! Please fork the repository and open a pull request with your proposed changes.

# Contact
For questions or feedback, please reach out at [selim.reza.uits@gmail.com].

# Happy gifting with Bestowe! 🎁✨
