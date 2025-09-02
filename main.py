import pygame
import sys
import os
import re
import home  # Import the home module

# Initialize pygame
pygame.init()

# Screen dimensions - increased height to fit the signup form
WIDTH, HEIGHT = 1000, 800  # Increased from 700 to 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("accidentsScene3DModeler")

# Colors
BACKGROUND_COLOR = (15, 25, 45)  # Dark blue background
TITLE_COLOR = (255, 255, 255)    # White
SUBTITLE_COLOR = (70, 170, 255)  # Light blue
TEXT_COLOR = (200, 220, 255)     # Light blueish white
BUTTON_COLOR = (0, 120, 215)     # Blue
BUTTON_HOVER_COLOR = (0, 80, 180)  # Darker blue
BUTTON_TEXT_COLOR = (255, 255, 255)  # White
OVERLAY_COLOR = (15, 25, 45, 200)  # Semi-transparent overlay
INPUT_COLOR = (240, 240, 240)    # Light gray for input fields
INPUT_TEXT_COLOR = (40, 40, 40)  # Dark gray for input text
LINK_COLOR = (100, 180, 255)     # Blue for links
ERROR_COLOR = (255, 80, 80)      # Red for error messages
SUCCESS_COLOR = (80, 200, 120)   # Green for success messages
POPUP_OVERLAY = (0, 0, 0, 180)   # Semi-transparent black for popup overlay
POPUP_BG = (25, 35, 60)          # Popup background color

# Fonts
title_font = pygame.font.SysFont("Arial", 48, bold=True)
subtitle_font = pygame.font.SysFont("Arial", 32, bold=True)
text_font = pygame.font.SysFont("Arial", 20)
button_font = pygame.font.SysFont("Arial", 22, bold=True)
input_font = pygame.font.SysFont("Arial", 18)
small_font = pygame.font.SysFont("Arial", 16)

# Try to load background image
try:
    background_image = pygame.image.load(os.path.join("images", "welcome.jpg"))
    background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))
    has_background = True
except:
    has_background = False
    print("Background image not found. Using colored background instead.")

# Popup dialog class
class PopupDialog:
    def __init__(self):
        self.active = False
        self.message = ""
        self.is_error = True
        self.ok_button = Button(0, 0, 100, 40, "OK")
        
    def show(self, message, is_error=True):
        self.active = True
        self.message = message
        self.is_error = is_error
        
        # Calculate popup dimensions based on message
        lines = message.split('\n')
        max_width = 0
        for line in lines:
            width = text_font.size(line)[0]
            if width > max_width:
                max_width = width
                
        popup_width = max(400, min(600, max_width + 60))
        popup_height = 180 + (len(lines) - 1) * 25
        
        self.rect = pygame.Rect(
            (WIDTH - popup_width) // 2,
            (HEIGHT - popup_height) // 2,
            popup_width,
            popup_height
        )
        
        # Position OK button at bottom center
        self.ok_button.rect.centerx = self.rect.centerx
        self.ok_button.rect.y = self.rect.y + popup_height - 60
        
    def handle_event(self, event, mouse_pos):
        if not self.active:
            return False
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.ok_button.rect.collidepoint(mouse_pos):
                self.active = False
                return True
                
        return False
        
    def update(self, mouse_pos):
        if self.active:
            self.ok_button.check_hover(mouse_pos)
            
    def draw(self, surface):
        if not self.active:
            return
            
        # Draw semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(POPUP_OVERLAY)
        surface.blit(overlay, (0, 0))
        
        # Draw popup background
        pygame.draw.rect(surface, POPUP_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=10)
        
        # Draw title
        title = "Error" if self.is_error else "Success"
        title_surf = subtitle_font.render(title, True, ERROR_COLOR if self.is_error else SUCCESS_COLOR)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.rect.y + 40))
        surface.blit(title_surf, title_rect)
        
        # Draw message (support multiline)
        lines = self.message.split('\n')
        for i, line in enumerate(lines):
            msg_surf = text_font.render(line, True, TEXT_COLOR)
            msg_rect = msg_surf.get_rect(center=(self.rect.centerx, self.rect.y + 90 + i * 25))
            surface.blit(msg_surf, msg_rect)
            
        # Draw OK button
        self.ok_button.draw(surface)

# Button class
class Button:
    def __init__(self, x, y, width, height, text, color=BUTTON_COLOR, hover_color=BUTTON_HOVER_COLOR):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=8)
        
        text_surface = button_font.render(self.text, True, BUTTON_TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def check_click(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

# Input Box class
class InputBox:
    def __init__(self, x, y, width, height, text='', placeholder='', is_password=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = INPUT_COLOR
        self.text = text
        self.placeholder = placeholder
        self.txt_surface = input_font.render(text, True, INPUT_TEXT_COLOR)
        self.active = False
        self.is_password = is_password
        self.error = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            # If the user clicked on the input_box rect
            if self.rect.collidepoint(event.pos):
                # Toggle the active variable
                self.active = not self.active
                self.error = False
            else:
                self.active = False
            # Change the current color of the input box
            self.color = (220, 220, 220) if self.active else INPUT_COLOR
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    self.active = False
                    self.color = INPUT_COLOR
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_TAB:
                    self.active = False
                    self.color = INPUT_COLOR
                    return "TAB"
                else:
                    self.text += event.unicode
                # Re-render the text
                display_text = '*' * len(self.text) if self.is_password else self.text
                self.txt_surface = input_font.render(display_text, True, INPUT_TEXT_COLOR)
        return False

    def update(self):
        # Resize the box if the text is too long
        width = max(400, self.txt_surface.get_width()+10)
        self.rect.w = width

    def draw(self, screen):
        # Blit the rect
        color = ERROR_COLOR if self.error else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, (180, 180, 180), self.rect, 2, border_radius=5)
        # Blit the text
        if self.text:
            display_text = '*' * len(self.text) if self.is_password else self.text
            text_surface = input_font.render(display_text, True, INPUT_TEXT_COLOR)
            screen.blit(text_surface, (self.rect.x+5, self.rect.y+5))
        elif not self.active:
            placeholder_surface = input_font.render(self.placeholder, True, (150, 150, 150))
            screen.blit(placeholder_surface, (self.rect.x+5, self.rect.y+5))

# Text Link class
class TextLink:
    def __init__(self, x, y, text, action=None):
        self.text = text
        self.rect = pygame.Rect(x, y, small_font.size(text)[0], small_font.size(text)[1])
        self.action = action
        self.is_hovered = False
        
    def draw(self, surface):
        color = (120, 200, 255) if self.is_hovered else LINK_COLOR
        text_surface = small_font.render(self.text, True, color)
        surface.blit(text_surface, self.rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def check_click(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos) and self.action:
                self.action()
                return True
        return False

# Application states
STATE_WELCOME = 0
STATE_LOGIN = 1
STATE_SIGNUP = 2
STATE_HOME = 3

current_state = STATE_WELCOME

# Welcome page content
welcome_title_text = "Revolutionize Accident Reconstruction."
welcome_subtitle_text = "Visualize, Analyze, Accelerate."
welcome_description_text = [
    "accidentsScene3DModeler transforms complex accident data into interactive 3D models.",
    "Gain unparalleled insights, enhance collaboration, and streamline reporting",
    "for law enforcement and insurance professionals. Engineered for precision",
    "and efficiency, it empowers you to recreate scenes with forensic accuracy,",
    "fostering clarity and informed decision-making."
]

# Login page content
login_title_text = "Welcome Back!"
login_subtitle_text = "Sign in to access your account."
login_email_placeholder = "john.doe@example.com"

# Signup page content
signup_title_text = "Create Account"
signup_subtitle_text = "Sign up to get started with accidentsScene3DModeler"

# Create a semi-transparent overlay surface
overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
overlay.fill(OVERLAY_COLOR)

# Input boxes for login page
email_input = InputBox(WIDTH//2 - 200, 280, 400, 40, '', login_email_placeholder)
password_input = InputBox(WIDTH//2 - 200, 370, 400, 40, '', 'Enter your password', is_password=True)

# Input boxes for signup page - adjusted spacing for better fit
signup_name_input = InputBox(WIDTH//2 - 200, 200, 400, 40, '', 'Full Name')
signup_email_input = InputBox(WIDTH//2 - 200, 270, 400, 40, '', 'Email Address')
signup_password_input = InputBox(WIDTH//2 - 200, 340, 400, 40, '', 'Create Password', is_password=True)
signup_confirm_input = InputBox(WIDTH//2 - 200, 410, 400, 40, '', 'Confirm Password', is_password=True)

# Buttons
login_button_welcome = Button(WIDTH//2 - 220, HEIGHT - 100, 200, 50, "Log In")
signup_button_welcome = Button(WIDTH//2 + 20, HEIGHT - 100, 200, 50, "Sign Up")
login_button_login = Button(WIDTH//2 - 200, 450, 400, 50, "Login")
google_button = Button(WIDTH//2 - 200, 520, 400, 50, "Sign in with Google", (220, 80, 60), (200, 60, 40))
signup_button_signup = Button(WIDTH//2 - 200, 520, 400, 50, "Create Account")
google_button_signup = Button(WIDTH//2 - 200, 590, 400, 50, "Sign up with Google", (220, 80, 60), (200, 60, 40))

# Text links
forgot_password_link = TextLink(WIDTH//2 - 60, 420, "Forgot password?")
login_link = TextLink(WIDTH//2 - 80, 660, "Already have an account? Log in")
signup_link = TextLink(WIDTH//2 - 100, 590, "Don't have an account? Sign up")
resources_link = TextLink(50, HEIGHT - 30, "Resources")
legal_link = TextLink(150, HEIGHT - 30, "Legal")

# Error message
error_message = ""
success_message = ""
terms_accepted = False

# Create popup dialog
popup_dialog = PopupDialog()

# Function to change state
def go_to_login():
    global current_state, error_message, success_message
    current_state = STATE_LOGIN
    error_message = ""
    success_message = ""

def go_to_welcome():
    global current_state, error_message, success_message
    current_state = STATE_WELCOME
    error_message = ""
    success_message = ""

def go_to_signup():
    global current_state, error_message, success_message, terms_accepted
    current_state = STATE_SIGNUP
    error_message = ""
    success_message = ""
    terms_accepted = False

def go_to_home():
    global current_state, error_message, success_message
    current_state = STATE_HOME
    error_message = ""
    success_message = ""

# Function to validate email format
def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# Function to validate password strength
def is_valid_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one number"
    if not any(char.isupper() for char in password):
        return False, "Password must contain at least one uppercase letter"
    return True, ""

# Function to handle login
def handle_login():
    global error_message, success_message
    
    # Reset errors
    email_input.error = False
    password_input.error = False
    
    # Demo login credentials
    if email_input.text == "test@gmail.com" and password_input.text == "123456789Tat":
        success_message = "Login successful! Redirecting..."
        popup_dialog.show(success_message, False)
        # Set a timer to redirect to home page after a brief delay
        pygame.time.set_timer(pygame.USEREVENT, 1500)  # 1.5 seconds delay
        return
        
    # Validate inputs
    if not email_input.text.strip():
        email_input.error = True
        error_message = "Please enter your email address"
        popup_dialog.show(error_message)
        return
        
    if not is_valid_email(email_input.text):
        email_input.error = True
        error_message = "Please enter a valid email address"
        popup_dialog.show(error_message)
        return
        
    if not password_input.text:
        password_input.error = True
        error_message = "Please enter your password"
        popup_dialog.show(error_message)
        return
        
    # If credentials don't match
    error_message = "Invalid email or password"
    popup_dialog.show(error_message)

# Function to handle signup
def handle_signup():
    global error_message, success_message, terms_accepted
    
    # Reset errors
    signup_name_input.error = False
    signup_email_input.error = False
    signup_password_input.error = False
    signup_confirm_input.error = False
    
    # Validate inputs
    if not signup_name_input.text.strip():
        signup_name_input.error = True
        error_message = "Please enter your full name"
        popup_dialog.show(error_message)
        return
        
    if not is_valid_email(signup_email_input.text):
        signup_email_input.error = True
        error_message = "Please enter a valid email address"
        popup_dialog.show(error_message)
        return
        
    is_strong, password_error = is_valid_password(signup_password_input.text)
    if not is_strong:
        signup_password_input.error = True
        error_message = password_error
        popup_dialog.show(error_message)
        return
        
    if signup_password_input.text != signup_confirm_input.text:
        signup_confirm_input.error = True
        error_message = "Passwords do not match"
        popup_dialog.show(error_message)
        return
        
    if not terms_accepted:
        error_message = "Please accept the Terms of Service and Privacy Policy"
        popup_dialog.show(error_message)
        return
        
    # If all validations pass
    success_message = "Account created successfully! You can now login."
    popup_dialog.show(success_message, False)
    # Clear form
    signup_name_input.text = ""
    signup_email_input.text = ""
    signup_password_input.text = ""
    signup_confirm_input.text = ""
    terms_accepted = False
    # Set a timer to go back to login after a brief delay
    pygame.time.set_timer(pygame.USEREVENT + 1, 2000)  # 2 seconds delay

# Set link actions
signup_link.action = go_to_signup
login_link.action = go_to_login

# Checkbox for terms acceptance
terms_checkbox_rect = pygame.Rect(WIDTH//2 - 210, 480, 20, 20)

# Main loop
running = True
clock = pygame.time.Clock()
active_input = None

while running:
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # Handle custom timer events
        if event.type == pygame.USEREVENT:
            pygame.time.set_timer(pygame.USEREVENT, 0)  # Cancel the timer
            go_to_home()
            
        if event.type == pygame.USEREVENT + 1:
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # Cancel the timer
            go_to_login()
            
        # Handle popup dialog events first
        if popup_dialog.active:
            if popup_dialog.handle_event(event, mouse_pos):
                continue
                
        if current_state == STATE_WELCOME:
            # Check for button clicks on welcome page
            if login_button_welcome.check_click(mouse_pos, event):
                go_to_login()
                
            if signup_button_welcome.check_click(mouse_pos, event):
                go_to_signup()
                
        elif current_state == STATE_LOGIN:
            # Handle input boxes
            email_input.handle_event(event)
            password_input.handle_event(event)
            
            # Check for button clicks on login page
            if login_button_login.check_click(mouse_pos, event):
                handle_login()
                
            if google_button.check_click(mouse_pos, event):
                print("Google sign-in clicked")
                # Add Google authentication here
                
            # Check text links
            forgot_password_link.check_click(mouse_pos, event)
            signup_link.check_click(mouse_pos, event)
            resources_link.check_click(mouse_pos, event)
            legal_link.check_click(mouse_pos, event)
            
        elif current_state == STATE_SIGNUP:
            # Handle input boxes
            signup_name_input.handle_event(event)
            signup_email_input.handle_event(event)
            signup_password_input.handle_event(event)
            signup_confirm_input.handle_event(event)
            
            # Check for button clicks on signup page
            if signup_button_signup.check_click(mouse_pos, event):
                handle_signup()
                
            if google_button_signup.check_click(mouse_pos, event):
                print("Google sign-up clicked")
                # Add Google authentication here
                
            # Check text links
            login_link.check_click(mouse_pos, event)
            resources_link.check_click(mouse_pos, event)
            legal_link.check_click(mouse_pos, event)
            
            # Handle terms checkbox
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if terms_checkbox_rect.collidepoint(mouse_pos):
                    terms_accepted = not terms_accepted
                    
        elif current_state == STATE_HOME:
            # Launch the home page
            home.run_home()
            # After returning from home page, go back to login
            go_to_login()
    
    # Update button hover state
    if current_state == STATE_WELCOME:
        login_button_welcome.check_hover(mouse_pos)
        signup_button_welcome.check_hover(mouse_pos)
    elif current_state == STATE_LOGIN:
        login_button_login.check_hover(mouse_pos)
        google_button.check_hover(mouse_pos)
        forgot_password_link.check_hover(mouse_pos)
        signup_link.check_hover(mouse_pos)
        resources_link.check_hover(mouse_pos)
        legal_link.check_hover(mouse_pos)
    elif current_state == STATE_SIGNUP:
        signup_button_signup.check_hover(mouse_pos)
        google_button_signup.check_hover(mouse_pos)
        login_link.check_hover(mouse_pos)
        resources_link.check_hover(mouse_pos)
        legal_link.check_hover(mouse_pos)
    
    # Update input boxes
    if current_state == STATE_LOGIN:
        email_input.update()
        password_input.update()
    elif current_state == STATE_SIGNUP:
        signup_name_input.update()
        signup_email_input.update()
        signup_password_input.update()
        signup_confirm_input.update()
        
    # Update popup dialog
    popup_dialog.update(mouse_pos)
    
    # Draw background
    if has_background:
        screen.blit(background_image, (0, 0))
    else:
        screen.fill(BACKGROUND_COLOR)
    
    # Draw overlay for better text readability
    screen.blit(overlay, (0, 0))
    
    if current_state == STATE_WELCOME:
        # Draw welcome page content
        title_surface = title_font.render(welcome_title_text, True, TITLE_COLOR)
        title_rect = title_surface.get_rect(center=(WIDTH//2, 100))
        screen.blit(title_surface, title_rect)
        
        subtitle_surface = subtitle_font.render(welcome_subtitle_text, True, SUBTITLE_COLOR)
        subtitle_rect = subtitle_surface.get_rect(center=(WIDTH//2, 170))
        screen.blit(subtitle_surface, subtitle_rect)
        
        for i, line in enumerate(welcome_description_text):
            text_surface = text_font.render(line, True, TEXT_COLOR)
            text_rect = text_surface.get_rect(center=(WIDTH//2, 250 + i*30))
            screen.blit(text_surface, text_rect)
        
        # Draw buttons
        login_button_welcome.draw(screen)
        signup_button_welcome.draw(screen)
        
    elif current_state == STATE_LOGIN:
        # Draw login page content
        title_surface = title_font.render(login_title_text, True, TITLE_COLOR)
        title_rect = title_surface.get_rect(center=(WIDTH//2, 120))
        screen.blit(title_surface, title_rect)
        
        subtitle_surface = text_font.render(login_subtitle_text, True, TEXT_COLOR)
        subtitle_rect = subtitle_surface.get_rect(center=(WIDTH//2, 170))
        screen.blit(subtitle_surface, subtitle_rect)
        
        # Draw input field labels
        email_label = text_font.render("Email Address", True, TEXT_COLOR)
        screen.blit(email_label, (WIDTH//2 - 200, 250))
        
        password_label = text_font.render("Password", True, TEXT_COLOR)
        screen.blit(password_label, (WIDTH//2 - 200, 340))
        
        # Draw input boxes
        email_input.draw(screen)
        password_input.draw(screen)
        
        # Draw buttons
        login_button_login.draw(screen)
        google_button.draw(screen)
        
        # Draw text links
        forgot_password_link.draw(screen)
        signup_link.draw(screen)
        
        # Draw footer links
        resources_link.draw(screen)
        legal_link.draw(screen)
        
    elif current_state == STATE_SIGNUP:
        # Draw signup page content with better spacing
        title_surface = title_font.render(signup_title_text, True, TITLE_COLOR)
        title_rect = title_surface.get_rect(center=(WIDTH//2, 100))
        screen.blit(title_surface, title_rect)
        
        subtitle_surface = text_font.render(signup_subtitle_text, True, TEXT_COLOR)
        subtitle_rect = subtitle_surface.get_rect(center=(WIDTH//2, 150))
        screen.blit(subtitle_surface, subtitle_rect)
        
        # Draw input boxes with labels and proper spacing
        name_label = text_font.render("Full Name", True, TEXT_COLOR)
        screen.blit(name_label, (WIDTH//2 - 200, 180))
        signup_name_input.draw(screen)
        
        email_label = text_font.render("Email Address", True, TEXT_COLOR)
        screen.blit(email_label, (WIDTH//2 - 200, 250))
        signup_email_input.draw(screen)
        
        password_label = text_font.render("Password", True, TEXT_COLOR)
        screen.blit(password_label, (WIDTH//2 - 200, 320))
        signup_password_input.draw(screen)
        
        confirm_label = text_font.render("Confirm Password", True, TEXT_COLOR)
        screen.blit(confirm_label, (WIDTH//2 - 200, 390))
        signup_confirm_input.draw(screen)
        
        # Draw terms checkbox with proper spacing
        pygame.draw.rect(screen, INPUT_COLOR, terms_checkbox_rect, border_radius=4)
        if terms_accepted:
            pygame.draw.rect(screen, BUTTON_COLOR, terms_checkbox_rect, border_radius=4)
            check_mark = button_font.render("✓", True, BUTTON_TEXT_COLOR)
            screen.blit(check_mark, (terms_checkbox_rect.x + 5, terms_checkbox_rect.y + 2))
        else:
            pygame.draw.rect(screen, (180, 180, 180), terms_checkbox_rect, 2, border_radius=4)
        
        terms_text = small_font.render("I agree to the Terms of Service and Privacy Policy", True, TEXT_COLOR)
        screen.blit(terms_text, (WIDTH//2 - 180, 480))
        
        # Draw buttons with proper spacing
        signup_button_signup.draw(screen)
        google_button_signup.draw(screen)
        
        # Draw text links with proper spacing
        login_link.draw(screen)
        
        # Draw footer links
        resources_link.draw(screen)
        legal_link.draw(screen)
    
    # Draw popup dialog on top of everything
    popup_dialog.draw(screen)
    
    # Update display
    pygame.display.flip()
    clock.tick(30)

# Quit pygame
pygame.quit()
sys.exit()