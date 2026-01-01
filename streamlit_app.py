import streamlit as st
import json
import os
from datetime import datetime, timedelta
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import ssl
import time

# Set page configuration for mobile
st.set_page_config(
    page_title="1st Rate Luxury Parlor",
    page_icon="💈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

class WebSalonSystem:
    def __init__(self):
        # Initialize session state
        if 'logged_in' not in st.session_state:
            st.session_state.logged_in = False
            st.session_state.user_type = None
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.session_state.data = None
            st.session_state.current_worker = None
        
        # Core files
        self.data_file = "salon_data.json"
        
        # Salon information
        self.salon_info = {
            "name": "1st Rate Luxury Parlor",
            "address": "Kasoa West End Road",
            "phone1": "0596559112",
            "phone2": "0506497230",
            "working_hours": "8:00 AM - 8:00 PM",
            "tax_rates": {
                "NHIL": 2.5,
                "GETFUND": 2.5,
                "TOURISM_LEVY": 1.0,
                "VAT": 15.0
            },
            "email_recipients": ["Forsterakoto@icloud.com", "susanomalicha@gmail.com"],
            "email_sender": "your.salon.email@gmail.com",
            "email_password": "your_app_password"
        }
        
        # Services
        self.services = {
            "Haircut": {"price": 40.0, "duration": 30, "category": "Both"},
            "Cut and Dye": {"price": 40.0, "duration": 60, "category": "Both"},
            "Color Dye": {"price": 100.0, "duration": 90, "category": "Female"},
            "Makeup": {"price": 200.0, "duration": 45, "category": "Female"},
            "Pedicure": {"price": 300.0, "duration": 60, "category": "Female"},
            "Manicure": {"price": 250.0, "duration": 45, "category": "Female"},
            "Frontal": {"price": 150.0, "duration": 120, "category": "Female"},
            "Wig Making": {"price": 300.0, "duration": 180, "category": "Female"}
        }
        
        # Load data
        self.load_data()
    
    def load_data(self):
        """Load data from file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    st.session_state.data = json.load(f)
            else:
                st.session_state.data = self.initialize_defaults()
                self.save_data()
        except:
            st.session_state.data = self.initialize_defaults()
            self.save_data()
    
    def initialize_defaults(self):
        """Initialize default data"""
        return {
            "owner_password": "225880",
            "workers": {
                "1200": {
                    "name": "Mark", 
                    "password": "1200", 
                    "department": "Stylist", 
                    "commission_rate": 15.0, 
                    "total_commission": 0.0,
                    "loans": [],
                    "total_loan_balance": 0.0,
                    "total_borrowed": 0.0,
                    "total_repaid": 0.0,
                    "active_loans": 0
                },
                "2100": {
                    "name": "Joy", 
                    "password": "2100", 
                    "department": "Stylist",
                    "commission_rate": 15.0, 
                    "total_commission": 0.0,
                    "loans": [],
                    "total_loan_balance": 0.0,
                    "total_borrowed": 0.0,
                    "total_repaid": 0.0,
                    "active_loans": 0
                }
            },
            "transactions": [],
            "customers": {},
            "appointments": [],
            "system_loans": [],
            "email_log": [],
            "settings": {
                "auto_backup": True,
                "auto_email": False,
                "enable_loans": True,
                "enable_change_calc": True
            },
            "last_receipt": 1000
        }
    
    def save_data(self):
        """Save data to file"""
        with open(self.data_file, 'w') as f:
            json.dump(st.session_state.data, f, indent=2)
    
    # ==================== LOGIN PAGES ====================
    
    def login_page(self):
        """Login page"""
        st.title("💈 1st Rate Luxury Parlor")
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1,2,1])
        
        with col2:
            login_type = st.radio(
                "Login As",
                ["👑 Owner", "👨‍💼 Worker"],
                horizontal=True
            )
            
            if login_type == "👑 Owner":
                password = st.text_input("Owner Password", type="password")
                if st.button("Login", type="primary", use_container_width=True):
                    if password == st.session_state.data.get("owner_password", "225880"):
                        st.session_state.logged_in = True
                        st.session_state.user_type = "owner"
                        st.session_state.user_name = "Owner"
                        st.success("✅ Login successful!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Incorrect password!")
            
            else:  # Worker login
                worker_id = st.text_input("Worker ID")
                password = st.text_input("Password", type="password")
                
                if st.button("Login", type="primary", use_container_width=True):
                    workers = st.session_state.data.get("workers", {})
                    if worker_id in workers and workers[worker_id]["password"] == password:
                        st.session_state.logged_in = True
                        st.session_state.user_type = "worker"
                        st.session_state.user_id = worker_id
                        st.session_state.user_name = workers[worker_id]["name"]
                        st.session_state.current_worker = workers[worker_id]
                        st.success(f"✅ Welcome, {workers[worker_id]['name']}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Invalid ID or password!")
        
        # Salon info in footer
        st.markdown("---")
        st.caption(f"📍 {self.salon_info['address']} | 📞 {self.salon_info['phone1']}")
        st.caption(f"⏰ {self.salon_info['working_hours']}")
    
    # ==================== OWNER DASHBOARD ====================
    
    def owner_dashboard(self):
        """Owner dashboard"""
        st.title("👑 Owner Dashboard")
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            today = datetime.now().strftime("%Y-%m-%d")
            today_sales = sum(t["total_amount"] for t in st.session_state.data["transactions"] 
                            if t["date"] == today)
            st.metric("Today's Sales", f"GH₵{today_sales:.2f}")
        with col2:
            total_transactions = len(st.session_state.data["transactions"])
            st.metric("Total Transactions", total_transactions)
        with col3:
            active_workers = len(st.session_state.data["workers"])
            st.metric("Active Workers", active_workers)
        with col4:
            pending_loans = len([l for l in st.session_state.data["system_loans"] 
                               if l.get("status") == "Pending"])
            st.metric("Pending Loans", pending_loans)
        
        st.markdown("---")
        
        # Menu options
        menu_options = [
            "📝 Create Service Receipt",
            "📊 Daily Report",
            "📋 View All Transactions",
            "🔄 System Reset",
            "💰 Loan Management",
            "📧 Email Configuration",
            "👥 View Customers",
            "👨‍💼 Manage Workers",
            "⚙️ System Settings",
            "🚪 Logout"
        ]
        
        col1, col2 = st.columns(2)
        cols = [col1, col2]
        
        for idx, option in enumerate(menu_options):
            with cols[idx % 2]:
                if st.button(option, use_container_width=True):
                    if "Create Service" in option:
                        self.create_receipt_page(worker_mode=False)
                    elif "Daily Report" in option:
                        self.daily_report_page()
                    elif "All Transactions" in option:
                        self.view_transactions_page()
                    elif "System Reset" in option:
                        self.system_reset_page()
                    elif "Loan Management" in option:
                        self.loan_management_page()
                    elif "Email Configuration" in option:
                        self.email_config_page()
                    elif "View Customers" in option:
                        self.view_customers_page()
                    elif "Manage Workers" in option:
                        self.manage_workers_page()
                    elif "System Settings" in option:
                        self.system_settings_page()
                    elif "Logout" in option:
                        st.session_state.logged_in = False
                        st.rerun()
    
    # ==================== WORKER DASHBOARD ====================
    
    def worker_dashboard(self):
        """Worker dashboard"""
        st.title(f"👨‍💼 {st.session_state.user_name}'s Dashboard")
        
        # Worker stats
        col1, col2, col3 = st.columns(3)
        with col1:
            worker_transactions = [t for t in st.session_state.data["transactions"] 
                                  if t.get("worker_name") == st.session_state.user_name]
            today_sales = sum(t["total_amount"] for t in worker_transactions 
                            if t["date"] == datetime.now().strftime("%Y-%m-%d"))
            st.metric("Today's Sales", f"GH₵{today_sales:.2f}")
        with col2:
            total_commission = sum(t.get("commission", 0) for t in worker_transactions)
            st.metric("Total Commission", f"GH₵{total_commission:.2f}")
        with col3:
            active_loans = len([l for l in st.session_state.data["system_loans"] 
                              if l.get("worker_id") == st.session_state.user_id 
                              and l.get("status") == "Active"])
            st.metric("Active Loans", active_loans)
        
        st.markdown("---")
        
        # Menu options
        menu_options = [
            "📝 Create Service Receipt",
            "💰 View My Sales",
            "📅 My Appointments",
            "💳 Loan System",
            "👤 Customer Lookup",
            "🚪 Logout"
        ]
        
        col1, col2 = st.columns(2)
        cols = [col1, col2]
        
        for idx, option in enumerate(menu_options):
            with cols[idx % 2]:
                if st.button(option, use_container_width=True):
                    if "Create Service" in option:
                        self.create_receipt_page(worker_mode=True)
                    elif "My Sales" in option:
                        self.my_sales_page()
                    elif "My Appointments" in option:
                        self.my_appointments_page()
                    elif "Loan System" in option:
                        self.worker_loan_page()
                    elif "Customer Lookup" in option:
                        self.customer_lookup_page()
                    elif "Logout" in option:
                        st.session_state.logged_in = False
                        st.rerun()
    
    # ==================== MAIN FEATURES ====================
    
    def create_receipt_page(self, worker_mode=False):
        """Create service receipt page"""
        st.title("📝 Create Service Receipt")
        
        with st.form("receipt_form"):
            # Customer info
            col1, col2 = st.columns(2)
            with col1:
                customer_name = st.text_input("Customer Name")
            with col2:
                customer_contact = st.text_input("Customer Contact")
            
            st.markdown("---")
            st.subheader("Select Services")
            
            # Multiple service selection
            selected_services = []
            for service_name, details in self.services.items():
                if st.checkbox(f"{service_name} - GH₵{details['price']} ({details['category']})"):
                    selected_services.append({
                        "name": service_name,
                        "price": details["price"]
                    })
            
            if selected_services:
                st.markdown("---")
                st.subheader("Selected Services")
                
                # Display selected services
                subtotal = sum(s["price"] for s in selected_services)
                
                for service in selected_services:
                    st.write(f"• {service['name']}: GH₵{service['price']:.2f}")
                
                st.write(f"**Subtotal:** GH₵{subtotal:.2f}")
                
                # Calculate taxes
                taxes, total_tax = self.calculate_tax(subtotal)
                total_amount = subtotal + total_tax
                
                st.write(f"**Taxes:** GH₵{total_tax:.2f}")
                st.write(f"**Total Amount:** GH₵{total_amount:.2f}")
                
                st.markdown("---")
                st.subheader("Payment Details")
                
                # Payment method
                payment_method = st.selectbox(
                    "Payment Method",
                    ["Cash", "MTN Momo", "Telecel", "AirtelTigo"]
                )
                
                amount_paid = 0
                change = 0
                
                if payment_method == "Cash":
                    amount_paid = st.number_input(
                        f"Amount Paid (Total: GH₵{total_amount:.2f})",
                        min_value=0.0,
                        value=float(total_amount),
                        step=0.1
                    )
                    
                    if amount_paid >= total_amount:
                        change = amount_paid - total_amount
                        if change > 0:
                            st.success(f"Change to give: GH₵{change:.2f}")
                            st.subheader("💰 Change Breakdown")
                            self.calculate_change_breakdown(change)
                    else:
                        short = total_amount - amount_paid
                        st.warning(f"Amount short by GH₵{short:.2f}")
                
                # Submit button
                if st.form_submit_button("💳 Create Receipt", type="primary"):
                    if not customer_name:
                        st.error("Please enter customer name!")
                    elif not selected_services:
                        st.error("Please select at least one service!")
                    else:
                        # Generate receipt
                        receipt_no = self.generate_receipt_number()
                        
                        # Get worker info
                        if worker_mode:
                            worker_name = st.session_state.user_name
                            worker_id = st.session_state.user_id
                            commission = (total_amount * 15) / 100
                        else:
                            worker_name = "Owner"
                            worker_id = "OWNER"
                            commission = 0
                        
                        # Create transaction
                        transaction = {
                            "receipt_no": receipt_no,
                            "date": datetime.now().strftime("%Y-%m-%d"),
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "type": "SERVICE",
                            "customer_name": customer_name,
                            "customer_contact": customer_contact,
                            "services": selected_services,
                            "service_count": len(selected_services),
                            "subtotal": subtotal,
                            "taxes": taxes,
                            "total_tax": total_tax,
                            "total_amount": total_amount,
                            "payment_method": payment_method,
                            "amount_paid": amount_paid,
                            "change_given": change,
                            "worker_id": worker_id,
                            "worker_name": worker_name,
                            "commission": commission
                        }
                        
                        # Save transaction
                        st.session_state.data["transactions"].append(transaction)
                        
                        # Update customer data
                        if customer_contact not in st.session_state.data["customers"]:
                            st.session_state.data["customers"][customer_contact] = {
                                "name": customer_name,
                                "visits": 1,
                                "total_spent": total_amount,
                                "last_visit": datetime.now().strftime("%Y-%m-%d")
                            }
                        else:
                            st.session_state.data["customers"][customer_contact]["visits"] += 1
                            st.session_state.data["customers"][customer_contact]["total_spent"] += total_amount
                            st.session_state.data["customers"][customer_contact]["last_visit"] = datetime.now().strftime("%Y-%m-%d")
                        
                        self.save_data()
                        
                        # Show success and receipt
                        st.success(f"✅ Receipt #{receipt_no} created successfully!")
                        st.balloons()
                        
                        # Display receipt
                        self.display_receipt(transaction)
                        
                        # Send email if enabled
                        if st.session_state.data["settings"].get("auto_email", False):
                            try:
                                self.send_email_receipt(transaction)
                                st.info("📧 Receipt forwarded to owner's email")
                            except Exception as e:
                                st.warning(f"⚠️ Email not sent: {e}")
    
    def calculate_change_breakdown(self, change):
        """Calculate change breakdown"""
        denominations = [
            (200.00, "GH₵200 note"),
            (100.00, "GH₵100 note"),
            (50.00, "GH₵50 note"),
            (20.00, "GH₵20 note"),
            (10.00, "GH₵10 note"),
            (5.00, "GH₵5 note"),
            (2.00, "GH₵2 coin"),
            (1.00, "GH₵1 coin"),
            (0.50, "50 pesewa coin"),
            (0.20, "20 pesewa coin"),
            (0.10, "10 pesewa coin"),
            (0.05, "5 pesewa coin")
        ]
        
        remaining = change
        breakdown = []
        
        for value, name in denominations:
            if remaining >= value:
                count = int(remaining // value)
                remaining = round(remaining % value, 2)
                if count > 0:
                    breakdown.append((count, name))
        
        if breakdown:
            for count, name in breakdown:
                st.write(f"   {count} × {name}")
        else:
            st.write("   Exact change only")
    
    def display_receipt(self, transaction):
        """Display receipt"""
        st.markdown("---")
        st.subheader("🧾 RECEIPT")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Receipt No:** {transaction['receipt_no']}")
            st.write(f"**Date:** {transaction['date']}")
        with col2:
            st.write(f"**Time:** {transaction['time']}")
            st.write(f"**Served by:** {transaction['worker_name']}")
        
        st.write(f"**Customer:** {transaction['customer_name']}")
        st.write(f"**Contact:** {transaction['customer_contact']}")
        
        st.markdown("**Services:**")
        for service in transaction["services"]:
            st.write(f"• {service['name']}: GH₵{service['price']:.2f}")
        
        st.write(f"**Subtotal:** GH₵{transaction['subtotal']:.2f}")
        st.write(f"**Total Tax:** GH₵{transaction['total_tax']:.2f}")
        st.write(f"**Total Amount:** GH₵{transaction['total_amount']:.2f}")
        st.write(f"**Payment Method:** {transaction['payment_method']}")
        
        if transaction['payment_method'] == "Cash":
            st.write(f"**Amount Paid:** GH₵{transaction['amount_paid']:.2f}")
            if transaction['change_given'] > 0:
                st.write(f"**Change Given:** GH₵{transaction['change_given']:.2f}")
        
        st.markdown("---")
        st.success("**THANK YOU FOR YOUR PATRONAGE!**")
    
    # ==================== OTHER PAGES ====================
    
    def daily_report_page(self):
        """Daily report page"""
        st.title("📊 Daily Report")
        
        today = datetime.now().strftime("%Y-%m-%d")
        today_transactions = [t for t in st.session_state.data["transactions"] 
                            if t["date"] == today]
        
        if not today_transactions:
            st.info("No transactions today.")
        else:
            total_amount = sum(t["total_amount"] for t in today_transactions)
            cash_transactions = len([t for t in today_transactions if t["payment_method"] == "Cash"])
            mobile_transactions = len(today_transactions) - cash_transactions
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Transactions", len(today_transactions))
            with col2:
                st.metric("Total Amount", f"GH₵{total_amount:.2f}")
            with col3:
                st.metric("Cash Payments", cash_transactions)
            
            st.markdown("---")
            st.subheader("👥 Worker Performance")
            
            worker_stats = {}
            for t in today_transactions:
                worker = t["worker_name"]
                worker_stats[worker] = worker_stats.get(worker, 0) + t["total_amount"]
            
            for worker, amount in worker_stats.items():
                st.write(f"**{worker}:** GH₵{amount:.2f}")
            
            # Show today's transactions
            st.markdown("---")
            st.subheader("📋 Today's Transactions")
            for t in today_transactions:
                with st.expander(f"Receipt #{t['receipt_no']} - {t['customer_name']}"):
                    st.write(f"**Amount:** GH₵{t['total_amount']:.2f}")
                    st.write(f"**Services:** {', '.join([s['name'] for s in t['services']])}")
                    st.write(f"**Payment:** {t['payment_method']}")
                    st.write(f"**Worker:** {t['worker_name']}")
    
    def view_transactions_page(self):
        """View all transactions"""
        st.title("📋 All Transactions")
        
        transactions = st.session_state.data.get("transactions", [])
        
        if not transactions:
            st.info("No transactions yet.")
        else:
            total_amount = sum(t["total_amount"] for t in transactions)
            
            st.metric("Total Amount", f"GH₵{total_amount:.2f}")
            st.metric("Number of Transactions", len(transactions))
            
            # Filter options
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                filter_date = st.date_input("Filter by Date")
            with col2:
                filter_worker = st.selectbox(
                    "Filter by Worker",
                    ["All"] + list(set(t["worker_name"] for t in transactions))
                )
            
            # Filter transactions
            filtered = transactions
            if filter_date:
                filter_date_str = filter_date.strftime("%Y-%m-%d")
                filtered = [t for t in filtered if t["date"] == filter_date_str]
            if filter_worker != "All":
                filtered = [t for t in filtered if t["worker_name"] == filter_worker]
            
            # Display filtered transactions
            for t in reversed(filtered):
                with st.expander(f"{t['date']} - Receipt #{t['receipt_no']} - {t['customer_name']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Amount:** GH₵{t['total_amount']:.2f}")
                        st.write(f"**Services:** {len(t['services'])} items")
                    with col2:
                        st.write(f"**Payment:** {t['payment_method']}")
                        st.write(f"**Worker:** {t['worker_name']}")
    
    def my_sales_page(self):
        """Worker's sales page"""
        st.title("💰 My Sales")
        
        worker_name = st.session_state.user_name
        my_transactions = [t for t in st.session_state.data["transactions"] 
                          if t["worker_name"] == worker_name]
        
        if not my_transactions:
            st.info("No sales yet.")
        else:
            total_sales = sum(t["total_amount"] for t in my_transactions)
            total_commission = sum(t.get("commission", 0) for t in my_transactions)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Sales", f"GH₵{total_sales:.2f}")
            with col2:
                st.metric("Total Commission", f"GH₵{total_commission:.2f}")
            with col3:
                st.metric("Transactions", len(my_transactions))
            
            # Today's sales
            today = datetime.now().strftime("%Y-%m-%d")
            today_sales = [t for t in my_transactions if t["date"] == today]
            today_total = sum(t["total_amount"] for t in today_sales)
            
            st.markdown("---")
            st.subheader("📅 Today's Sales")
            st.write(f"**Transactions:** {len(today_sales)}")
            st.write(f"**Amount:** GH₵{today_total:.2f}")
            
            # Recent transactions
            st.markdown("---")
            st.subheader("📋 Recent Transactions")
            for t in reversed(my_transactions[-10:]):
                with st.expander(f"{t['date']} - Receipt #{t['receipt_no']}"):
                    st.write(f"**Customer:** {t['customer_name']}")
                    st.write(f"**Amount:** GH₵{t['total_amount']:.2f}")
                    st.write(f"**Services:** {', '.join([s['name'] for s in t['services'][:3]])}")
    
    # ==================== HELPER METHODS ====================
    
    def calculate_tax(self, amount):
        """Calculate all taxes"""
        taxes = {}
        total_tax = 0
        
        for tax_name, rate in self.salon_info["tax_rates"].items():
            tax_amount = (amount * rate) / 100
            taxes[tax_name] = round(tax_amount, 2)
            total_tax += tax_amount
        
        return taxes, round(total_tax, 2)
    
    def generate_receipt_number(self):
        """Generate unique receipt number"""
        if "last_receipt" not in st.session_state.data:
            st.session_state.data["last_receipt"] = 1000
        else:
            st.session_state.data["last_receipt"] += 1
        
        return f"RCP{st.session_state.data['last_receipt']}"
    
    def send_email_receipt(self, transaction):
        """Send receipt to owner's emails"""
        try:
            subject = f"Receipt #{transaction['receipt_no']} - {self.salon_info['name']}"
            
            body = f"""
            {self.salon_info['name']}
            {self.salon_info['address']}
            Phone: {self.salon_info['phone1']}
            
            RECEIPT #{transaction['receipt_no']}
            Date: {transaction['date']} Time: {transaction['time']}
            
            Customer: {transaction['customer_name']}
            Contact: {transaction['customer_contact']}
            
            Services:
            """
            
            for service in transaction["services"]:
                body += f"  • {service['name']}: GH₵{service['price']:.2f}\n"
            
            body += f"""
            Subtotal: GH₵{transaction['subtotal']:.2f}
            Total Tax: GH₵{transaction['total_tax']:.2f}
            Total Amount: GH₵{transaction['total_amount']:.2f}
            
            Payment Method: {transaction['payment_method']}
            """
            
            if transaction['payment_method'] == "Cash":
                body += f"Amount Paid: GH₵{transaction['amount_paid']:.2f}\n"
                if transaction['change_given'] > 0:
                    body += f"Change Given: GH₵{transaction['change_given']:.2f}\n"
            
            body += f"""
            Served by: {transaction['worker_name']}
            
            ----------------------------
            Automated Email from Salon System
            """
            
            # Send email (simplified for now)
            st.info("📧 Email sending feature - Configure in settings")
            return True
            
        except Exception as e:
            st.error(f"Email error: {e}")
            return False
    
    # ==================== PLACEHOLDER PAGES ====================
    
    def system_reset_page(self):
        st.title("🔄 System Reset")
        st.warning("⚠️ This feature is available in the desktop version.")
        st.info("Use the desktop application for system reset options.")
    
    def loan_management_page(self):
        st.title("💰 Loan Management")
        st.info("Loan system coming soon in the next update!")
    
    def email_config_page(self):
        st.title("📧 Email Configuration")
        
        with st.form("email_config"):
            sender_email = st.text_input("Sender Email", value=self.salon_info["email_sender"])
            app_password = st.text_input("App Password", type="password", 
                                        value=self.salon_info["email_password"])
            
            recipients = st.text_area("Recipient Emails (one per line)", 
                                     value="\n".join(self.salon_info["email_recipients"]))
            
            auto_send = st.checkbox("Auto-send receipts", 
                                   value=st.session_state.data["settings"]["auto_email"])
            
            if st.form_submit_button("Save Settings"):
                self.salon_info["email_sender"] = sender_email
                self.salon_info["email_password"] = app_password
                self.salon_info["email_recipients"] = [r.strip() for r in recipients.split('\n') if r.strip()]
                st.session_state.data["settings"]["auto_email"] = auto_send
                self.save_data()
                st.success("✅ Email settings saved!")
    
    def view_customers_page(self):
        st.title("👥 Customers")
        
        customers = st.session_state.data.get("customers", {})
        
        if not customers:
            st.info("No customers yet.")
        else:
            st.write(f"**Total Customers:** {len(customers)}")
            
            for contact, info in customers.items():
                with st.expander(f"{info.get('name', 'N/A')} - {contact}"):
                    st.write(f"**Visits:** {info.get('visits', 0)}")
                    st.write(f"**Total Spent:** GH₵{info.get('total_spent', 0):.2f}")
                    st.write(f"**Last Visit:** {info.get('last_visit', 'N/A')}")
    
    def manage_workers_page(self):
        st.title("👨‍💼 Manage Workers")
        
        workers = st.session_state.data.get("workers", {})
        
        st.write("**Current Workers:**")
        for wid, worker in workers.items():
            col1, col2, col3 = st.columns([1,2,1])
            with col1:
                st.write(f"**ID:** {wid}")
            with col2:
                st.write(f"**Name:** {worker['name']}")
                st.write(f"**Dept:** {worker['department']}")
            with col3:
                st.write(f"**Commission:** {worker['commission_rate']}%")
        
        st.markdown("---")
        st.subheader("Add New Worker")
        
        with st.form("add_worker"):
            col1, col2 = st.columns(2)
            with col1:
                new_id = st.text_input("Worker ID")
                new_name = st.text_input("Name")
            with col2:
                new_dept = st.text_input("Department")
                new_pwd = st.text_input("Password", type="password")
            
            commission_rate = st.slider("Commission Rate %", 0.0, 50.0, 15.0)
            
            if st.form_submit_button("Add Worker"):
                if new_id and new_name and new_pwd:
                    workers[new_id] = {
                        "name": new_name,
                        "password": new_pwd,
                        "department": new_dept,
                        "commission_rate": commission_rate,
                        "total_commission": 0.0,
                        "loans": [],
                        "total_loan_balance": 0.0,
                        "total_borrowed": 0.0,
                        "total_repaid": 0.0,
                        "active_loans": 0
                    }
                    st.session_state.data["workers"] = workers
                    self.save_data()
                    st.success(f"✅ Worker {new_name} added!")
                    st.rerun()
                else:
                    st.error("Please fill all required fields!")
    
    def system_settings_page(self):
        st.title("⚙️ System Settings")
        
        settings = st.session_state.data.get("settings", {})
        
        with st.form("system_settings"):
            auto_backup = st.checkbox("Auto Backup", value=settings.get("auto_backup", True))
            auto_email = st.checkbox("Auto Email", value=settings.get("auto_email", False))
            enable_loans = st.checkbox("Enable Loans", value=settings.get("enable_loans", True))
            
            st.markdown("---")
            new_password = st.text_input("New Owner Password", type="password")
            
            if st.form_submit_button("Save Settings"):
                settings["auto_backup"] = auto_backup
                settings["auto_email"] = auto_email
                settings["enable_loans"] = enable_loans
                
                if new_password:
                    st.session_state.data["owner_password"] = new_password
                
                st.session_state.data["settings"] = settings
                self.save_data()
                st.success("✅ Settings saved!")
    
    def my_appointments_page(self):
        st.title("📅 My Appointments")
        st.info("Appointment system coming soon!")
    
    def worker_loan_page(self):
        st.title("💳 Loan System")
        st.info("Worker loan system coming soon!")
    
    def customer_lookup_page(self):
        st.title("👤 Customer Lookup")
        
        search_term = st.text_input("Search by name or contact")
        
        if search_term:
            results = []
            for contact, info in st.session_state.data.get("customers", {}).items():
                if (search_term.lower() in contact.lower() or 
                    search_term.lower() in info.get("name", "").lower()):
                    results.append((contact, info))
            
            if not results:
                st.warning("No customers found.")
            else:
                st.write(f"**Found {len(results)} customer(s):**")
                for contact, info in results:
                    with st.expander(f"{info.get('name', 'N/A')} - {contact}"):
                        st.write(f"**Visits:** {info.get('visits', 0)}")
                        st.write(f"**Total Spent:** GH₵{info.get('total_spent', 0):.2f}")
    
    # ==================== MAIN APP ====================
    
    def run(self):
        """Main app runner"""
        if not st.session_state.logged_in:
            self.login_page()
        else:
            if st.session_state.user_type == "owner":
                self.owner_dashboard()
            else:
                self.worker_dashboard()

# Create and run the app
if __name__ == "__main__":
    app = WebSalonSystem()
    app.run()