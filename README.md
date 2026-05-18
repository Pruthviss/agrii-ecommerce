# 🌾 Agrii — Farm Fresh E-Commerce Platform

![Django](https://img.shields.io/badge/Django-6.0.5-green)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange)
![TailwindCSS](https://img.shields.io/badge/CSS-TailwindCSS-38bdf8)

A full-stack Django e-commerce web application that connects local farmers directly with buyers, enabling fresh farm produce to reach consumers efficiently and transparently.

---

## 📌 Project Overview

**Agrii (FarmFresh)** is a farmer-to-buyer e-commerce platform inspired by real-world platforms like BigBasket and Amazon. The platform acts as a trusted middleman between farmers and buyers:

- **Farmers** register, list, and manage their agricultural products
- **Buyers** browse, search, filter, and purchase fresh produce
- **Admin** manages the platform, processes orders, and updates order status

---

## 🚀 Features

### 👨‍🌾 Farmer Features
- Register as a Farmer with a dedicated profile
- Add, Edit, Delete products with images
- View and manage their own product listings
- Toggle product availability

### 🛒 Buyer Features
- Browse all available products in a responsive grid
- Search products by name
- Filter by category (Vegetables, Fruits, Grains, Dairy)
- Sort by price (low/high) or newest
- Add products to cart with quantity control
- Update or remove cart items (AJAX — no page reload)
- Place orders and view order history
- Cancel pending orders

### 🔐 Authentication
- Role-based registration (Farmer / Buyer)
- Role-aware login with separate tabs for Farmer and Buyer
- Password reset via email
- Session management
- Farmers blocked from placing orders

### ⚙️ Admin Features
- Full Django admin panel
- Manage all users, products, orders
- Update order status (Pending → Processing → Completed)
- Cancel orders
- Manage farmer profiles

---

## 🛠️ Tech Stack

| Technology | Usage |
|------------|-------|
| Python 3.14 | Backend language |
| Django 6.0.5 | Web framework |
| SQLite | Database |
| Tailwind CSS (CDN) | Frontend styling |
| JavaScript (Fetch API) | AJAX cart operations |
| Pillow | Image handling |
| Django Auth | Authentication & password reset |

---

## 📁 Project Structure

Ecomm__Agrii/
├── farmer_ecommerce/       # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── store/                  # Main app
│   ├── models.py           # Database models
│   ├── views.py            # Business logic
│   ├── urls.py             # URL routing
│   ├── forms.py            # Django forms
│   ├── admin.py            # Admin configuration
│   ├── context_processors.py
│   └── migrations/
├── templates/              # HTML templates
│   ├── base.html
│   ├── partials/
│   │   ├── nav.html
│   │   └── footer.html
│   ├── registration/       # Auth templates
│   └── store/              # Store templates
│       ├── buyer/
│       └── farmer/
├── static/                 # Static files
│   ├── css/
│   ├── js/
│   └── images/
├── media/                  # Uploaded images
├── manage.py
└── requirements.txt

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.x
- pip

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/yourusername/agrii-ecommerce.git
cd agrii-ecommerce/Ecomm__Agrii
```

**2. Create virtual environment**
```bash
python -m venv venv
```

**3. Activate virtual environment**
```bash
# Windows
.\venv\Scripts\Activate.ps1

# Mac/Linux
source venv/bin/activate
```

**4. Install dependencies**
```bash
pip install -r requirements.txt
```

**5. Run migrations**
```bash
python manage.py migrate
```

**6. Create superuser**
```bash
python manage.py createsuperuser
```

**7. Run the development server**
```bash
python manage.py runserver
```

**8. Open in browser**

http://127.0.0.1:8000/

---

## 🗄️ Database Models

| Model | Description |
|-------|-------------|
| FarmerProfile | Extends User with farmer details |
| Product | Product listings with category, price, image |
| Cart | Shopping cart per user/session |
| CartItem | Individual items in cart |
| Order | Placed orders with status tracking |
| OrderItem | Individual items in an order |

---

## 📦 Product Categories

| Category | Products |
|----------|----------|
| 🥦 Vegetables | Cucumber, Carrot, Broccoli, Pumpkin, Bitter Gourd, Chilli, Tomato, Potato, Cauliflower, Onion |
| 🍎 Fruits | Mango, Grapes, Orange, Pineapple, Pear, Guava, Jackfruit, Blueberry, Raspberry, Watermelon |
| 🌾 Grains | Wheat Berries, Oatmeal, Finger Millet, Brown Rice, Buckwheat, Corn, Amaranth, Kaniwa, Rice, Chena |
| 🥛 Dairy | Butter, Milk, Curd, Ghee, Cheese, Buttermilk, Paneer |

---

## 🔄 Order Flow

Buyer places order
↓
PENDING
↓
Admin verifies & processes
↓
PROCESSING
↓
Order delivered
↓
COMPLETED
Buyer can cancel → CANCELLED (only when PENDING)

---

## 🌐 Key URLs

| URL | Description |
|-----|-------------|
| `/` | Home page with product listings |
| `/register/` | Register as Farmer or Buyer |
| `/login/` | Role-aware login |
| `/farmer/dashboard/` | Farmer dashboard |
| `/farmer/products/add/` | Add new product |
| `/buyer/dashboard/` | Buyer dashboard |
| `/cart/` | Shopping cart |
| `/checkout/` | Place order |
| `/orders/` | Order history |
| `/admin/` | Django admin panel |
| `/password-reset/` | Password reset |

---

## 🔒 Security Features

- CSRF protection on all forms
- Login required for protected views
- Farmers blocked from buyer actions
- Role-based access control
- Django password validation

---

## 🚧 Future Improvements

- Payment gateway integration (Razorpay/Stripe)
- Real-time order tracking
- Farmer earnings dashboard
- Product ratings and reviews
- Mobile app (React Native)
- Email notifications for order updates
- Delivery tracking system

---

## 👨‍💻 Developer

**Pruthvi**
- Project: Agrii — Farm Fresh E-Commerce
- Tech: Django, Python, Tailwind CSS
- Year: 2026

---

## 📄 License

This project is for educational purposes.