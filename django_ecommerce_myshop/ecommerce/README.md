# AURELLE — Django E-Commerce Website

A full-featured e-commerce site built with Django using the MVT (Model-View-Template) pattern.

## Features

**Storefront**
- Home page with featured products & category shortcuts
- Product listing with category filter, search, sorting, pagination
- Product detail pages with image, stock status, related products
- Responsive Bootstrap 5 UI

**Cart**
- Session-based cart (works for guests, no login required)
- Add to cart, update quantity, remove item
- Stock-aware quantity limits

**Checkout & Orders**
- Guest or logged-in checkout with shipping details form
- Order confirmation page
- Automatic stock deduction on order placement
- Order history & order detail pages for logged-in users

**Accounts**
- Registration, login, logout
- User profile page

**Admin (backend management)**
- Fully customized Django admin at `/admin/`
- Add/edit products with image upload, price, discount price, stock, category
- Inline product gallery images
- Bulk-editable fields directly from the product list (price, stock, availability, featured)
- Order management with status updates (pending → processing → shipped → delivered)
- Category management

## Project Structure

```
ecommerce/
├── ecommerce_project/     # Project settings, root urls
├── store/                 # Products, categories, browsing
├── cart/                  # Session cart logic
├── orders/                # Checkout, orders
├── accounts/               # Auth (register/login/profile)
├── templates/              # All HTML templates (Bootstrap 5)
├── static/css/style.css    # Custom styling
├── media/                  # Uploaded product/category images
└── manage.py
```

## Setup

1. **Create a virtual environment & install dependencies**
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

3. **Create an admin (superuser) account**
   ```bash
   python manage.py createsuperuser
   ```

4. **(Optional) Seed demo products**
   ```bash
   python manage.py seed_demo
   ```
   This creates 3 categories and 12 sample products with placeholder images so you have something to browse immediately.

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   - Storefront: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Managing Products (Admin Panel)

1. Go to `/admin/` and log in with your superuser account.
2. Click **Categories** → **Add Category** to create a category (e.g. "Electronics").
3. Click **Products** → **Add Product**:
   - Fill in name, category, description
   - Set price (and optional discount price for sales)
   - Upload a main image
   - Set stock quantity
   - Check "available" to publish it, "featured" to show it on the homepage
4. Saved products immediately appear on the storefront.
5. From the product list view you can bulk-edit price, stock, availability and featured status inline without opening each record.
6. **Orders** in the admin let you see items ordered, mark orders as paid, and update fulfillment status.

## Notes for Production

Before deploying, make sure to:
- Set `DEBUG = False` in `settings.py`
- Set a proper `SECRET_KEY` via environment variable
- Configure `ALLOWED_HOSTS`
- Use a real database (PostgreSQL recommended) instead of SQLite
- Serve static/media files via a proper storage backend (e.g. WhiteNoise or S3)
- Add a payment gateway (Stripe/PayPal) integration in the checkout flow — the current checkout is "order on delivery / manual payment" style and doesn't process live payments
- Use a production web server (gunicorn/uWSGI + nginx) instead of `runserver`

## What's New

### Order Tracking
- Every order now has a unique `tracking_number` and a public tracking page at `/orders/track/<tracking_number>/` — no login required. The link is included in every order email.
- Customers without the direct link can look their order up at **Track Order** (navbar, visible to everyone) by entering their order number + checkout email (`/orders/track/`).
- A visual progress timeline shows Pending → Processing → Shipped → Out for Delivery → Delivered, plus a full status-change history log (new `OrderStatusHistory` model).
- Logged-in customers still see tracking info on their existing `Order Detail` / `Order History` pages.

### Email Notifications
- Configured via standard Django email settings in `settings.py` (`EMAIL_BACKEND`, `EMAIL_HOST`, etc.), all overridable with environment variables. Defaults to the console backend so it works out of the box in development — set `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` plus SMTP credentials to send real email.
- **Order confirmation email** is sent automatically right after checkout, with the order summary and a "Track My Order" button/link.
- **Order status update email** is sent automatically any time an order's status changes — including from the Django admin (single edit or the inline `list_editable` status column) — via a `post_save` signal in `orders/signals.py`, so it fires no matter where the status is updated.
- Both emails are sent as HTML with a plain-text fallback (`templates/emails/`).

### Authentication UI
- Login and Sign Up are now a single, tab-based page (`templates/accounts/auth.html`) with a premium two-column layout: a branded visual panel on the left, and the tabs/forms on the right. Fully responsive — the visual panel collapses on tablet/mobile.
- URLs are unchanged (`/accounts/login/`, `/accounts/register/`), so existing links still work; each tab simply posts to its own view, and validation errors redisplay the correct tab.

### Cart UI
- Replaced the old delete icon with a realistic trash-bin icon in a circular button with hover/press animations.
- The quantity field and "Update" button were combined into a single pill-shaped, icon-driven control that matches the app's premium visual language.

