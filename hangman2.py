import pygame
import random
import sys
import os 
import sqlite3
from pygame import mixer
from tkinter import *
from tkinter import messagebox
import re

# Initialize Pygame
pygame.init()

# Define the main screen
HEIGHT = 600
WIDTH = 800
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hangman Game")
Background = pygame.image.load("paper.png")
pygame.time.set_timer(pygame.USEREVENT, 1000)
# Set colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (26, 35, 79)
RED = (255, 0, 0)

# Set the fonts
title_font = pygame.font.Font('Prilly Monly.ttf', 120)
subtitle_font = pygame.font.Font('Prilly Monly.ttf', 100)
FONT = pygame.font.Font('Prilly Monly.ttf', 30)
FONTlet = pygame.font.Font('Prilly Monly.ttf', 30)
FONTlab = pygame.font.Font('Prilly Monly.ttf', 40)
FONThint = pygame.font.Font('Prilly Monly.ttf', 24)

# Instantiate the mixer
song = pygame.mixer.Sound('song.mp3')
song.set_volume(0.01)
countdown = pygame.mixer.Sound('countdown.mp3')
loser = pygame.mixer.Sound('loser.mp3')
wrong = pygame.mixer.Sound('wrong.mp3')
wrong.set_volume(0.2)
clapp = pygame.mixer.Sound('clapp.mp3')
click = pygame.mixer.Sound('click.mp3')
click.set_volume(3)
write = pygame.mixer.Sound('writting.mp3')
song.set_volume(0.1)

# Define game variables
name_text = ''
easy_word = ''
easy_bt = False
hard_word = ''
hard_bt = False
buttons = []
guessed = []
chance = 0
score = 0
word = ""
# Create a list object to keep hangman pictures
PICs = [pygame.image.load('hangman0.png'), pygame.image.load('hangman1.png'), pygame.image.load('hangman2.png'), pygame.image.load('hangman3.png'), pygame.image.load('hangman4.png'), pygame.image.load('hangman5.png'), pygame.image.load('hangman6.png')]

# Create a clock object to keep track of time
clock = pygame.time.Clock()
# Set the initial timer value
timer = 60  # time in seconds

# create a dictinary of hint to word
word_hints={"Aardvark":"African mammal with a long snout",
      "Zeitgeist":"The spirit or mood of the time",
      "Vuvuzela":"A loud, trumpet-like instrument","Unfathomable":"Impossible to understand or explain",
    "Quixotic":"Idealistic but impractical","Palaver":"A fuss or commotion","Obfuscate":"To make something obscure or unclear"
      ,"Numinous":"Having a sacred or spiritual quality","Melancholy":"Sadness or gloom","Liquefy":"To change from a solid to a liquid","Insouciant":"Carefree or indifferent"
      ,"Extemporaneous":"Spoken or done without preparation","Discombobulate":"To confuse or bewilder someone",
       "Catastrophe":"A major disaster","Bamboozle":"Trick or deceive someone","zero":"number, the first number"
       ,"water":"liquid, essential for life","tree":"plant, has a trunk, branches, and leaves","sun":"star, gives off light and heat",
       "school":"building, where children go to learn","red":"color, bright, warm","pen":"object, used to write",
       "mouse":"animal, small, furry, has a long tail","milk":"liquid, comes from cows, is white","man":"human, male",
       "like":"verb, to enjoy something","key":"object, used to open locks","fish":"animal, lives in water, has gills",
       "tree":"plant, has a trunk,branches,and leaves","eat":"verb,to consume food","ball":"toy, round, bounces",
         "car":"vehicle, has four wheels, and engine","house":"building, has a roof, walls, and a door"}







# Connect to the database or create it if it doesn't exist
conn = sqlite3.connect('hangman.db')

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

# Create the table if it doesn't exist
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        score INTEGER DEFAULT 0
    )
''')


# Function to retrieve the user's score
#input username : string
# output score:intger
def get_user_score(username):
    cursor.execute("SELECT score FROM users WHERE username=?", (username,))
    score = cursor.fetchone()
    if score:
        return score[0]
    else:
        return 0

# Function to update the user's score
#input username : string score :intger
# output username:string  and new score:intger
def update_user_score(username, score):
    cursor.execute("UPDATE users SET score=? WHERE username=?", (score, username))
    conn.commit()

# Function to add a new user to the database
#input username, password : string
# output  alert massege according to the error
def register_user(username, password):
    # Check if username meets minimum length requirement
    if len(username) < 4:
        messagebox.showinfo('Alert',"Username should be at least 4 characters long.")
        return
    # Check if password meets minimum length requirement
    if len(password) < 6:
        messagebox.showinfo('Alert',"Password should be at least 6 characters long.")
        return
    # Check if username already exists in the database (case-insensitive)
    cursor.execute("SELECT id FROM users WHERE LOWER(username) = LOWER(?)", (username,))
    result = cursor.fetchone()
    if result:
       messagebox.showinfo('Alert',"Username already exists.")
       return
    # Check if username contains only alphanumeric characters and underscore
    if not re.match("^[a-zA-Z0-9_]+$", username):
        messagebox.showinfo('Alert',"Username can only contain letters, numbers, and underscore.")
        return
    # Insert the new user into the database
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    print("Registration successful!")
  # Function to validate  login
#input username, password : string
# output  check the login True or False
def validate_login(username, password):
    cursor.execute("SELECT password FROM users WHERE username=?", (username,))
    result = cursor.fetchone()
    if result:
        stored_password = result[0]
        if password == stored_password:
             messagebox.showinfo('Alert','Succeful login')
             return True
        else:
             messagebox.showinfo('Alert',"Incorrect password.")
             return False
    else:
        messagebox.showinfo('Alert',"Username not found.")
        print("Username not found.")
        return False


HIGH_SCORE_FILE = "score.txt" # Text file to store high scores


# Define a function to read the high scores from the file
#input file name: file
# output  high score as dictionary
def read_high_scores(file_path):
    high_scores = {}
    with open(file_path, 'r') as f:
        for line in f:
            name, score = line.strip().split(':')
            high_scores[name] = int(score)
    return high_scores
# Define a function to write the high scores to the file
def write_high_scores(file_path, high_scores):
    with open(file_path, 'w') as f:
        for name, score in high_scores.items():
            f.write(f"{name}:{score}\n")


# Define a function to draw  high score screen write the high scores 
def high_score():
    global score
    global name_text
    # Display the background image
    WIN.blit(Background, (0, 0))
    
    # Render the "HIGH SCORE" text
    menu_text = subtitle_font.render("HIGH SCORE", True, (70, 130, 180))
    WIN.blit(menu_text, ((WIDTH - menu_text.get_width()) / 2 + 50, 60))
    
    # Render the "NAME" label
    name_labl = FONTlab.render("NAME", True, (255, 0, 0))
    WIN.blit(name_labl, (260, 200))
    
    # Render the "SCORE" label
    score_labl = FONTlab.render("SCORE", True, (171, 219, 227))
    WIN.blit(score_labl, (510, 200))
    
    # Draw separator lines
    pygame.draw.rect(WIN, BLACK, [430, 197, 3, 320])
    pygame.draw.rect(WIN, BLACK, [230, 240, 425, 3])
    
    # Draw the "Back" button
    back_button = pygame.Rect((WIDTH - 600) / 2, 545, 120, 50)
    pygame.draw.rect(WIN, BLACK, back_button, 4, 5)
    button_text3 = FONT.render("Back", True, (0, 0, 0))
    WIN.blit(button_text3, ((back_button.x + 15, back_button.y + 15)))
    
    # Read the high scores from the file
    high_scores = read_high_scores(HIGH_SCORE_FILE)
    
    if score > 0:
        # Update the high scores with the current player's score
        high_scores[name_text] = score
        y = 260
        
        # Sort the high scores and display them
        for name_text, score in sorted(high_scores.items(), key=lambda x: x[1], reverse=True):
            name_surface = FONT.render(name_text, True, (BLACK))
            WIN.blit(name_surface, (280, y))
            score_surface = FONT.render(str(score), True, (BLACK))
            WIN.blit(score_surface, (530, y))
            y += 45
            if y > 600:
                break
        
        # Write the updated high scores to the file
        write_high_scores(HIGH_SCORE_FILE, high_scores)
    else:
        print("Not in high score")
    
    # Update the user's score
    update_user_score(name_text, score)
        
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if back_button.collidepoint(event.pos):
                lose()
             
    pygame.display.update()


#  Define a function to  draw level screen
def level():
    global name_text
    global word
    global easy_bt
    global hard_bt
    while True:
        # Fill the window with white color
        WIN.fill((255, 255, 255))
        
        # Display the background image
        WIN.blit(Background, (0, 0))
        
        # Load and display the pen image
        pic = pygame.image.load('pen.png')
        WIN.blit(pic, (600, 210))
        
        # Load and display the help button image
        help_button = pygame.image.load('help.png')
        WIN.blit(help_button, (720, 18))
        
        # Render the title text
        title = title_font.render("HANGMAN", True, BLUE)
        WIN.blit(title, (((WIDTH - title.get_width()) / 2), 0))
        
        # Render the welcome message with the player's name
        msg = FONTlab.render("Welcome " + str(name_text).upper() + ", please choose the level:", True, RED)
        WIN.blit(msg, (110, 160))
        
        # Draw the help circle button
        help_c = pygame.draw.circle(WIN, BLACK, (746, 40), 23, 1)
        
        # Render the "EASY" button
        button_easy = pygame.Rect((WIDTH - 300) / 2, 240, 300, 60)
        buttonaeasy_text = FONT.render("EASY", True, BLACK)
        pygame.draw.rect(WIN, (0, 0, 0), button_easy, 4)
        WIN.blit(buttonaeasy_text, (button_easy.x + 90, button_easy.y + 10))
        
        # Render the "HARD" button
        hard_button = pygame.Rect((WIDTH - 300) / 2, 330, 300, 60)
        buttonhard_text = FONT.render("HARD", True, BLACK)
        pygame.draw.rect(WIN, BLACK, hard_button, 4)
        WIN.blit(buttonhard_text, (hard_button.x + 90, hard_button.y + 10))
        
        # Render the "LOG OUT" button
        button_logout = pygame.Rect((WIDTH - 300) / 2, 420, 300, 60)
        buttonlogout_text = FONT.render("LOG OUT", True, BLACK)
        pygame.draw.rect(WIN, (0, 0, 0), button_logout, 4)
        WIN.blit(buttonlogout_text, (button_logout.x + 100, button_logout.y + 20))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if button_easy.collidepoint(event.pos):
                    click.play()
                    easy_bt = True
                    easy_word = randomWord("word.txt")
                    word = easy_word
                    game()
                elif hard_button.collidepoint(event.pos):
                    click.play()
                    hard_bt = True
                    hard_word = randomWord("hard_word.txt")
                    word = hard_word
                    game()
                elif help_c.collidepoint(event.pos):
                    click.play()
                    help_game()
                elif button_logout.collidepoint(event.pos):
                    click.play()
                    start()
        
        reset()
        pygame.display.update()

# Define function to draw game screen 
def redraw():
    global guessed
    global PICs
    global chance
    global score
    global timer
    
    # Fill the window with white color
    WIN.fill((255, 255, 255))
    
    # Display the background image
    WIN.blit(Background, (0, 0))
    
    # Display the word with the correctly guessed letters
    spaced = empty(word, guessed)
    label1 = FONTlab.render(spaced, 1, BLUE)
    pygame.draw.rect(WIN, BLACK, [590, 110, 3, 520])
    WIN.blit(label1, (160, 460))
    
    # Display the hangman image based on the number of wrong guesses
    pic = PICs[chance]
    WIN.blit(pic, (150, 210))
    
    # Display the score
    score_draw = FONT.render('Score: ' + str(score), 1, RED)
    WIN.blit(score_draw, (120, 35))
    
    # Display the hint
    hint_draw1 = FONTlab.render("Hint:", 1, RED)
    WIN.blit(hint_draw1, (110, 80))
    hint_draw = FONThint.render("It's " + str(word_hints[word]), 1, BLUE)
    WIN.blit(hint_draw, (110, 130))
    
    # Display the label for guessing a letter
    labl2 = FONTlet.render('Guess a letter:', 1, RED)
    WIN.blit(labl2, (600, 80))
    
    # Display the timer
    timer_text = FONT.render("Time: " + str(int(timer)), True, (0, 0, 0))
    WIN.blit(timer_text, (650, 35))
    # Display the back button 
    back_button = pygame.Rect((WIDTH-600)/2, 545, 120, 50)
    pygame.draw.rect(WIN, BLACK, back_button,4 ,5)
    button_text3 = FONT.render("Back", True,(0, 0, 0))
    WIN.blit(button_text3, ((back_button.x+15, back_button.y+15)))
    # Buttons
    for i in range(26):
        if buttons[i][2]:
            # Display the letter button
            label = FONTlet.render(chr(buttons[i][3]), 1, BLUE)
            WIN.blit(label, (buttons[i][0] - (label.get_width() / 2), buttons[i][1] - (label.get_height() / 2)))
        elif not buttons[i][2]:
            # Display the disabled letter button with an "X"
            labe2 = FONTlet.render("X", 1, (255, 0, 0))
            WIN.blit(labe2, (buttons[i][0] - (labe2.get_width() / 2), buttons[i][1] - (labe2.get_height() / 2)))
    
    pygame.display.update()

# Define a function to read a random word from the file
#input file name: file
# output  random word 
def randomWord(file_path): 
    file = open(file_path,"r")
    f = file.readlines()
    i = random.randrange(0, len(f) - 1)
    return f[i][:-1]
# Define a function to check letter in  the word 
#input letter : char 
# output  true or false 
def hang(guess):
    if guess.lower() not in word.lower():
        return True
    else:
        return False
# Define a function to check letter in  the word  
#input letter : List of guessed letters and the word  
# output  masked word 
def empty(word, guessed=[]):
    global score
    
    emptyWord = ''  # Variable to store the word with empty spaces and guessed letters
    
    guessedLetters = guessed  # List of guessed letters
    
    # Iterate over each character in the word
    for x in range(len(word)):
        if word[x] != ' ':
            # If the character is not a space, add an underscore (_) to indicate an empty space
            emptyWord += '_ '
            
            # Check if the character has been guessed
            for i in range(len(guessedLetters)):
                if word[x].upper() == guessedLetters[i]:
                    # If the character has been guessed, replace the underscore with the guessed letter
                    emptyWord = emptyWord[:-2]  # Remove the last underscore and space
                    emptyWord += word[x].upper() + ' '  # Add the guessed letter with a space
        elif word[x] == ' ':
            # If the character is a space, add a space to the empty word
            emptyWord += ' '
    
    return emptyWord



# Define a function to check clicked button 
#input letter : x,y postions 
# output  none 
def button_click(x, y):
    # Iterate over each button and check if the clicked position is within its bounds
    for i in range(len(buttons)):
        if x < buttons[i][0] + 20 and x > buttons[i][0] - 20:
            if y < buttons[i][1] + 20 and y > buttons[i][1] - 20:
                # Return the ASCII value of the clicked button
                return buttons[i][3]
    
    # If no button is clicked, return None
    return None
# the result screen function 
def end(winner=False):
    global score
    winTxt = 'Wooooow !  '
    con = "Your Score is: "
    
    # Redraw the screen and add a delay for visual effect
    redraw()
    pygame.time.delay(1000)
    
    # Clear the window and display the background image
    WIN.fill((255, 255, 255))
    WIN.blit(Background, (0, 0))
    
    # Create the end button
    end_button = pygame.Rect((WIDTH-300)/2, 330, 300, 60)
    buttoncont_text = FONT.render("End Game", True, BLACK)
    
    # Draw the end button
    pygame.draw.rect(WIN, BLACK, end_button, 4)
    WIN.blit(buttoncont_text, (end_button.x+90, end_button.y+10))
    
    # Create the continue button
    button_again = pygame.Rect((WIDTH-300)/2, 230, 300, 60)
    buttonagain_text = FONT.render("Continue", True, BLACK)
    
    # Draw the continue button
    pygame.draw.rect(WIN, (0, 0, 0), button_again, 4)
    WIN.blit(buttonagain_text, (button_again.x+90, button_again.y+10))
    
    # Render and display the score label
    con_lab = FONTlab.render(con + str(score), 1, RED)
    
    if winner == True:
        clapp.play()
        label = FONTlab.render(winTxt, 1, BLUE)
        
        # Reset the winner flag
        contniue()
    else:
        loser.play()
        lose()
    
    # Display an additional image
    pic = pygame.image.load('pen.png')
    WIN.blit(pic, (600, 210))
    
    # Display the win/lose message and the score
    WIN.blit(label, ((WIDTH-label.get_width())/2, 120))
    WIN.blit(con_lab, ((WIDTH-con_lab.get_width())/2, 160))
    
    pygame.display.update()
    
    again = True
    while again:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_again.collidepoint(event.pos):
                    again = False
                if end_button.collidepoint(event.pos):
                    lose()
# to reset game function
def reset():
    global chance
    global guessed
    global buttons
    global easy_word
    global hard_word
    global score
    global timer
    global word
    for i in range(len(buttons)):
        buttons[i][2] = True
    chance = 0
    score = 0
    guessed = []
    easy_word = randomWord("word.txt")
    hard_word = randomWord("hard_word.txt")
    timer=60




 # to continue  game function
def contniue():
    global chance
    global guessed
    global buttons
    global easy_word
    global hard_word
    global timer
    global word
    for i in range(len(buttons)):
        buttons[i][2] = True
    chance = 0
    guessed = []
    easy_word = randomWord("word.txt")
    hard_word = randomWord("hard_word.txt")
    if easy_bt==True :
         word=easy_word
    elif easy_bt==True :
         word=hard_word 
   
# Setup buttons
gab = 50
for i in range(26):
    if i < 3:
        y = 145
        x = 350 + (gab * (i+6))   
    elif(i>=3 and i<6):
        x =350+ (gab* (i+3))
        y = 190
    elif(i>=6 and i<9):
        x =350+ (gab* (i))
        y = 235
    elif(i>=9 and i<12):
        x =350+ (gab* (i- 3))
        y = 280
    elif(i>=12 and i<15):
        x =350+ (gab* (i-6))
        y = 322
    elif(i>=15 and i<18):
        x =350+ (gab* (i-9))
        y = 365
    elif(i>=18 and i<21):
        x =350+ (gab* (i- 12))
        y = 410
    elif(i>=21 and i<24):
        x =350+ (gab* (i- 15))
        y = 455 
    elif(i>=24 and i<27):
        x =350+ (gab* (i- 18)+25)
        y = 500
    buttons.append([ x, y,  True, 65 + i])
    # buttons.append([, x_pos, y_pos, , visible, char])

#  Define a hangman game over screen
def lose():
    global score
    while True:
        loser.set_volume(.1)
        loser.play()
        
        # Clear the window and display the background image
        WIN.fill((255, 255, 255))
        WIN.blit(Background, (0, 0))
        
        # Display an additional image
        pic = pygame.image.load('pen.png') 
        WIN.blit(pic, (600, 210))
        
        # Render and display the "GAME OVER" text
        menu_text = subtitle_font.render("GAME OVER", True, (70, 130, 180))
        WIN.blit(menu_text, ((WIDTH-menu_text.get_width())/2, 60))
        
        # Render and display the score text
        title_text2 = FONTlab.render("YOUR SCORE IS: " + str(score), True, RED)
        WIN.blit(title_text2, (((WIDTH-title_text2.get_width())/2, 160)))
        
        # Create the play again button
        button_again = pygame.Rect((WIDTH-300)/2, 240, 300, 60)
        buttonagain_text = FONT.render("Play Again", True, BLACK)
        
        # Draw the play again button
        pygame.draw.rect(WIN, (0, 0, 0), button_again, 4)
        WIN.blit(buttonagain_text, (button_again.x+90, button_again.y+10))
        
        # Create the high score button
        score_button = pygame.Rect((WIDTH-300)/2, 330, 300, 60)
        buttonscore_text = FONT.render("High Score", True, BLACK)
        
        # Draw the high score button
        pygame.draw.rect(WIN, BLACK, score_button, 4)
        WIN.blit(buttonscore_text, (score_button.x+90, score_button.y+10))
        
        # Create the logout button
        button_logout = pygame.Rect((WIDTH-300)/2, 420, 300, 60)
        buttonlogout_text = FONT.render("LOG OUT", True, 4,)
        
        # Draw the logout button
        pygame.draw.rect(WIN, (0, 0, 0), button_logout, 4)
        WIN.blit(buttonlogout_text, (button_logout.x+100, button_logout.y+20))
        # Handle events 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_again.collidepoint(event.pos):
                    click.play()
                    pygame.time.delay(10)
                    level()
                if score_button.collidepoint(event.pos):
                    click.play()
                    pygame.time.delay(10)
                    while True:
                        high_score()
                if button_logout.collidepoint(event.pos):
                    click.play()
                    pygame.time.delay(10)
                    start()
                    
        pygame.display.update()


# Define screen to help the player to play 
def help_game():
    Background = pygame.image.load("paper.png")
    while True:
        WIN.fill((255, 255, 255))
        WIN.blit(Background, (0, 0))
        
        # Display an additional image
        pic = pygame.image.load('pen.png') 
        WIN.blit(pic, (600, 210))
        
        # Render and display the "How to play game??" text
        help_text = FONTlet.render("How to play game??", True, RED)
        WIN.blit(help_text, (80, 30))
        
        # Render and display the instructions
        help_text = FONTlet.render("*First you have only one minute to guess the word", True, BLUE)
        WIN.blit(help_text, (80, 75))
        help_text = FONTlet.render("*Every correct letter you win 20 marks", True, BLUE)
        WIN.blit(help_text, (80, 120))
        help_text = FONTlet.render("**Every wrong letter you lose 5 marks", True, BLUE)
        WIN.blit(help_text, (80, 160))
        help_text = FONTlet.render("*Every correct word you win 100 marks", True, BLUE)
        WIN.blit(help_text, (80, 210))
        
        # Create the back button
        back_button = pygame.Rect((WIDTH-600)/2, 545, 120, 50)
        
        # Draw the back button
        pygame.draw.rect(WIN, BLACK, back_button, 4, 5)
        button_text3 = FONT.render("Back", True, (0, 0, 0))
        WIN.blit(button_text3, (back_button.x+15, back_button.y+15))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    level()
        
        pygame.display.update()


easy_word = randomWord("word.txt")
hard_word = randomWord("hard_word.txt")

#  Define a hangman game loop
def game():
    global chance  # global variable for the number of chances
    global score  # global variable for the score
    global easy_word  # global variable for easy word
    global timer  # global variable for the timer
    global hard_word  # global variable for hard word
    
    while True:
        redraw()  # redraw the game screen
        pygame.time.delay(10)  # add a small delay to control the game speed
        song.stop()  # stop playing the background song
        back_button = pygame.Rect((WIDTH-600)/2, 545, 120, 50)
        pygame.draw.rect(WIN, BLACK, back_button,4 ,5)
        button_text3 = FONT.render("Back", True,(0, 0, 0))
        WIN.blit(button_text3, ((back_button.x+15, back_button.y+15)))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Timer event
            if event.type == pygame.USEREVENT:
                timer -= 1  # decrement the timer
                if timer == 5:
                    countdown.play()  # play the countdown sound when timer reaches 5
                if timer < 0:  # if the timer runs out
                    lose()  # end the game
                    
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                clickPos = pygame.mouse.get_pos()
                letter = button_click(clickPos[0], clickPos[1])  # get the clicked letter
                if letter is not None:
                    guessed.append(chr(letter))  # add the guessed letter to the list of guessed letters
                    buttons[letter - 65][2] = False  # disable the button for the guessed letter
                    
                    if hang(chr(letter)):  # if the guessed letter is incorrect
                        if chance != 6:
                            chance += 1  # increment the chance count
                            score -= 5  # decrease the score by 5
                            wrong.play()  # play the wrong sound
                            wrong.set_volume(.1)  # set the volume of the wrong sound
                        else:
                            end(False)  # end the game if all chances are used up
                    else:
                        print(empty(word, guessed))  # print the partially filled word
                        score += 20  # increase the score by 20 for correct guess
                        write.play()  # play the write sound
                        
                        if empty(word, guessed).count('_') == 0:  # if all letters are guessed correctly
                            end(True)  # end the game with a win
                            score += 50  # increase the score by 50 for winning
                elif back_button.collidepoint(event.pos):
                    level()

#  Define a function to register screen
def regist():
    Background = pygame.image.load("paper.png")  # Load the background image
    
    name_text = ''  # Initialize the name input text
    password_text = ''  # Initialize the password input text
    name_active = True  # Set the name input as active
    password_active = False  # Set the password input as inactive
    
    while True:
        WIN.fill((255, 255, 255))  # Fill the window with white color
        WIN.blit(Background, (0, 0))  # Draw the background image
        pic = pygame.image.load('pen.png')
        WIN.blit(pic, (600, 210))  # Draw an image on the screen
        
        name_box = pygame.Rect(270, 310, 200, 35)  # Create a rectangle for the name input box
        password_box = pygame.Rect(270, 355, 200, 35)  # Create a rectangle for the password input box
        register_button = pygame.Rect(310, 415, 140, 50)  # Create a rectangle for the register button
        
        pygame.draw.rect(WIN, BLACK, name_box, 2)  # Draw the name input box
        pygame.draw.rect(WIN, BLACK, password_box, 2)  # Draw the password input box
        pygame.draw.rect(WIN, BLACK, register_button, 4, 5)  # Draw the register button
        
        title = title_font.render("HANGMAN", True, BLUE)  # Render the title text
        msg = FONTlab.render("Create name and password ...", True, RED)  # Render the message text
        username_surface = FONT.render('Name :', True, BLACK)  # Render the username label text
        password_surface = FONT.render('Password :', True, BLACK)  # Render the password label text
        regist_surface = FONT.render('Sign Up', True, BLACK)  # Render the register button text
        
        WIN.blit(title, (((WIDTH - title.get_width()) / 2), 0))  # Draw the title on the screen
        WIN.blit(msg, (110, 200))  # Draw the message on the screen
        WIN.blit(username_surface, (110, 300))  # Draw the username label on the screen
        WIN.blit(password_surface, (110, 345))  # Draw the password label on the screen
        WIN.blit(regist_surface, ((330, 420)))  # Draw the register button on the screen
        
        username_input_surface = FONT.render(name_text, True, BLUE)  # Render the username input text
        password_input_surface = FONT.render('*' * len(password_text), True, BLUE)  # Render the password input text
        
        WIN.blit(username_input_surface, (name_box.x + 5, name_box.y))  # Draw the username input text on the screen
        WIN.blit(password_input_surface, (password_box.x + 5, password_box.y))  # Draw the password input text on the screen
        
        back_button = pygame.Rect((WIDTH - 600) / 2, 545, 120, 50)  # Create a rectangle for the back button
        pygame.draw.rect(WIN, BLACK, back_button, 4, 5)  # Draw the back button
        
        button_text3 = FONT.render("Back", True, (0, 0, 0))  # Render the text for the back button
        WIN.blit(button_text3, ((back_button.x + 15, back_button.y + 15)))  # Draw the back button text on the screen
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if name_box.collidepoint(event.pos):
                    name_active = True  # Set the name input as active
                    password_active = False  # Set the password input as inactive
                    
                elif password_box.collidepoint(event.pos):
                    password_active = True  # Set the password input as active
                    name_active = False  # Set the name input as inactive
                    
                elif register_button.collidepoint(event.pos):
                    click.play()  # Play a sound effect
                    register_user(name_text, password_text)  # Register the user
                    start()  # Go back to the start screen
                    
                elif back_button.collidepoint(event.pos):
                    start()  # Go back to the start screen
                    
                else:
                    name_active = False  # Set the name input as inactive
                    password_active = False  # Set the password input as inactive
                    
            elif event.type == pygame.KEYDOWN:
                if name_active:
                    if event.key == pygame.K_BACKSPACE:
                        name_text = name_text[:-1]  # Remove the last character from the name input text
                    elif event.unicode.isalnum():
                        name_text += event.unicode  # Add the typed character to the name input text
                        
                elif password_active:
                    if event.key == pygame.K_BACKSPACE:
                        password_text = password_text[:-1]  # Remove the last character from the password input text
                    elif event.unicode.isalnum():
                        password_text += event.unicode  # Add the typed character to the password input text
                        
        pygame.display.update()  # Update the display
def help():
    Background = pygame.image.load("paper.png")  # Load the background image
    
    while True:
        WIN.fill((255, 255, 255))  # Fill the window with white color
        WIN.blit(Background, (0, 0))  # Draw the background image
        pic = pygame.image.load('pen.png')
        WIN.blit(pic, (600, 210))  # Draw an image on the screen
        
        help = FONTlet.render("How to create account??", True, RED)  # Render the help title text
        WIN.blit(help, ((80, 30)))  # Draw the help title on the screen
        
        help = FONTlet.render("*First you press sign up to create username and password", True, BLUE)
        WIN.blit(help, ((80, 75)))  # Draw the first help instruction on the screen
        
        help = FONTlet.render("*the username length shouldn't be less than 4 characters", True, BLUE)
        WIN.blit(help, ((80, 120)))  # Draw the second help instruction on the screen
        
        help = FONTlet.render("*the username could consist of letters or numbers or _", True, BLUE)
        WIN.blit(help, ((80, 160)))  # Draw the third help instruction on the screen
        
        help = FONTlet.render("*the password length shouldn't be less than 6 characters", True, BLUE)
        WIN.blit(help, ((80, 210)))  # Draw the fourth help instruction on the screen
        
        back_button = pygame.Rect((WIDTH - 600) / 2, 545, 120, 50)  # Create a rectangle for the back button
        pygame.draw.rect(WIN, BLACK, back_button, 4, 5)  # Draw the back button
        
        button_text3 = FONT.render("Back", True, (0, 0, 0))  # Render the text for the back button
        WIN.blit(button_text3, ((back_button.x + 15, back_button.y + 15)))  # Draw the back button text on the screen
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    start()  # Go back to the start screen
                    
        pygame.display.update()  # Update the display
def start():
    global song
    global name_text
    password_text = ''
    name_active = True
    password_active = False
    
    while True:
        song.play()  # Play the music
        song.set_volume(.05)  # Set the volume of the music
        
        WIN.fill((255, 255, 255))  # Fill the window with white color
        WIN.blit(Background, (0, 0))  # Draw the background image
        pic = pygame.image.load('pen.png')
        WIN.blit(pic, (600, 210))  # Draw an image on the screen
        
        help_button = pygame.image.load('help.png')
        WIN.blit(help_button, (720, 18))  # Draw the help button on the screen
        
        name_box = pygame.Rect(270, 310, 200, 35)  # Create a rectangle for the name input box
        password_box = pygame.Rect(270, 355, 200, 35)  # Create a rectangle for the password input box
        login_button = pygame.Rect(310, 415, 130, 50)  # Create a rectangle for the login button
        register_button = pygame.Rect(310, 505, 130, 50)  # Create a rectangle for the register button
        
        pygame.draw.rect(WIN, BLACK, name_box, 2)  # Draw the name input box
        pygame.draw.rect(WIN, BLACK, password_box, 2)  # Draw the password input box
        pygame.draw.rect(WIN, BLACK, login_button, 4, 5)  # Draw the login button
        pygame.draw.rect(WIN, BLACK, register_button, 4, 5)  # Draw the register button
        
        title = title_font.render("HANGMAN", True, BLUE)  # Render the game title
        msg = FONTlab.render("Please enter name and password ...", True, RED)  # Render the message
        username_surface = FONT.render('Name :', True, BLACK)  # Render the username label
        password_surface = FONT.render('Password :', True, BLACK)  # Render the password label
        login_surface = FONT.render('Sign In', True, BLACK)  # Render the login button text
        or_surface = FONT.render('or', True, BLUE)  # Render the 'or' text
        regist_surface = FONT.render('Sign Up', True, BLACK)  # Render the register button text
        
        WIN.blit(title, (((WIDTH - title.get_width()) / 2), 0))  # Draw the game title on the screen
        WIN.blit(msg, (110, 200))  # Draw the message on the screen
        WIN.blit(username_surface, (110, 300))  # Draw the username label on the screen
        WIN.blit(password_surface, (110, 345))  # Draw the password label on the screen
        WIN.blit(login_surface, ((330, 420)))  # Draw the login button on the screen
        WIN.blit(or_surface, ((360, 475)))  # Draw the 'or' text on the screen
        WIN.blit(regist_surface, ((330, 515)))  # Draw the register button on the screen
        
        username_input_surface = FONT.render(name_text, True, BLUE)  # Render the username input text
        password_input_surface = FONT.render('*' * len(password_text), True, BLUE)  # Render the password input text
        
        WIN.blit(username_input_surface, (name_box.x + 5, name_box.y))  # Draw the username input text on the screen
        WIN.blit(password_input_surface, (password_box.x + 5, password_box.y))  # Draw the password input text on the screen
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if name_box.collidepoint(event.pos):
                    name_active = True  # Set the name input as active
                    password_active = False  # Set the password input as inactive
                    
                elif password_box.collidepoint(event.pos):
                    password_active = True  # Set the password input as active
                    name_active = False  # Set the name input as inactive
                    
                elif login_button.collidepoint(event.pos):
                    click.play()  # Play a sound effect
                    validate_login(name_text, password_text)  # Log in the user
                    level()
                elif register_button.collidepoint(event.pos):
                    click.play()  # Play a sound effect
                    regist()  # Go to the registration screen
                    
                elif event.pos[0] > 720 and event.pos[0] < 790 and event.pos[1] > 18 and event.pos[1] < 90:
                    help()  # Go to the help screen
                    
                else:
                    name_active = False  # Set the name input as inactive
                    password_active = False  # Set the password input as inactive
                    
            elif event.type == pygame.KEYDOWN:
                if name_active:
                    if event.key == pygame.K_BACKSPACE:
                        name_text = name_text[:-1]  # Remove the last character from the name input text
                    elif event.unicode.isalnum():
                        name_text += event.unicode  # Add the typed character to the name input text
                        
                elif password_active:
                    if event.key == pygame.K_BACKSPACE:
                        password_text = password_text[:-1]  # Remove the last character from the password input text
                    elif event.unicode.isalnum():
                        password_text += event.unicode  # Add the typed character to the password input text
                        
        pygame.display.update()  # Update the display
start()