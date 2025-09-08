"""
Assignment: Mars Rover Photo Viewer
Student Name:Samson Fakiye
Student ID:
Email:
Section Number:
Description: This program allows users to choose a Mars rover, input a date, and view the available photos taken by the rover on that date.
Date Created: Sept 7, 2025
Updates: Sept 7th
"""

from requests import get
import re
import json
from PIL import Image
from io import BytesIO
from menu import Menu

API_KEY = "ZC33eyFiEPx-02ueyAD3"
url_rovers = f"https://api.nasa.gov/mars-photos/api/v1/rovers?api_key={API_KEY}"

# Define the MarsPhotoApp class to handle the application logic
class MarsPhotoApp:
    '''Main class for managing the Mars Rover photo viewing app'''

    def __init__(self):
        # Initialize the app with default values
        self.selected_rover = None
        self.selected_date = None
        self.photo_urls = []
        self.current_page = 0

        # Setup the main menu and the photo viewing menu
        self.main_menu = Menu(
            title="Main Menu",
            message="Select a rover to view its photos (e.g., Curiosity):",
            auto_clear=False
        )
        self.main_menu.set_prompt(">")

        self.photos_menu = Menu(
            title="Photo Menu",
            message="Select a photo or 'Return to Main Menu':",
            auto_clear=False
        )
        self.photos_menu.set_prompt(">")

        # Populate the main menu with available rovers
        rover_options = self.get_rover_options()
        self.main_menu.set_options(rover_options)

    # Fetch available Mars rovers from the NASA API
    def get_rovers(self):
        response = get(url_rovers)
        rovers_data = response.json()
        return rovers_data.get("rovers", [])

    # Generate options for the main menu based on available rovers
    def get_rover_options(self):
        rover_options = []
        for rover in self.get_rovers():
            rover_name = rover["name"]
            option = (rover_name, self.select_rover, {"rover_name": rover_name})
            rover_options.append(option)
        rover_options.append(("Exit", self.exit_program))  # Add an exit option to the menu
        return rover_options

    # Handle the exit logic for the program
    def exit_program(self):
        print("Exiting the Mars Rover Photo Viewer.")
        exit()

    # Choose a rover and prompt the user for a date
    def select_rover(self, rover_name):
        self.selected_rover = rover_name
        regex = r"^\d{4}-\d{2}-\d{2}$"
        while True:
            self.selected_date = input("Enter a date (YYYY-MM-DD) or 'Exit' to return to the main menu: ")
            if self.selected_date.lower() == "exit":
                self.photos_menu.close()
                self.main_menu.open()  # Go back to the main menu
            else:
                # Check if the date matches the valid format
                if re.match(regex, self.selected_date):
                    self.fetch_photo_urls()
                    break

    # Fetch photo URLs for the selected rover and date
    def fetch_photo_urls(self):
        url = f"https://api.nasa.gov/mars-photos/api/v1/rovers/{self.selected_rover}/photos?earth_date={self.selected_date}&api_key={API_KEY}"
        response = get(url)
        photos_data = response.json()
        self.photo_urls = [photo["img_src"] for photo in photos_data.get("photos", [])]
        self.current_page = 0
        self.show_photos_menu()  # Display the photo selection menu

    # Show the photo menu with available photos for the selected date
    def show_photos_menu(self):
        # Set up the title and prompt for the photo menu
        self.photos_menu.set_title(f"{self.selected_rover} Photos for {self.selected_date}")
        self.photos_menu.set_message("Choose a photo or 'Return to Main Menu':")
        self.photos_menu.set_prompt(">")

        # Define the range of photos to display based on the current page
        start_idx = self.current_page * 10
        end_idx = (self.current_page + 1) * 10
        current_page_photos = self.photo_urls[start_idx:end_idx]
        self.update_photo_menu_options(current_page_photos)

        while True:
            user_choice = self.photos_menu.open()  # Display the menu and get user choice

            if callable(user_choice):
                user_choice()
            elif user_choice == "Return to Main Menu":
                self.main_menu.open()  # Go back to the main menu
                break

    # Update the menu with options for the current photos
    def update_photo_menu_options(self, photo_urls):
        photo_options = []
        for i, photo_url in enumerate(photo_urls, 1):
            photo_option = (f"Photo {i}", self.display_photo, {"url": photo_url})
            photo_options.append(photo_option)

        if self.current_page > 0:
            photo_options.append(("Previous Page", self.show_previous_page))
        if len(photo_urls) >= 10:
            photo_options.append(("Next Page", self.show_next_page))

        photo_options.append(("Return to Main Menu", self.main_menu.open))

        self.photos_menu.set_options(photo_options)

    # Show the next page of photos
    def show_next_page(self):
        if self.current_page < len(self.photo_urls) // 10:
            self.current_page += 1
            start_idx = self.current_page * 10
            end_idx = (self.current_page + 1) * 10
            next_page_photos = self.photo_urls[start_idx:end_idx]
            self.update_photo_menu_options(next_page_photos)

    # Show the previous page of photos
    def show_previous_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            start_idx = self.current_page * 10
            end_idx = (self.current_page + 1) * 10
            previous_page_photos = self.photo_urls[start_idx:end_idx]
            self.update_photo_menu_options(previous_page_photos)

    # Display a selected photo using the Pillow library
    def display_photo(self, url):
        response = get(url)
        img = Image.open(BytesIO(response.content))
        img.show()
        img.close()

    # Run the application by opening the main menu
    def run(self):
        self.main_menu.open()

# Entry point for running the MarsPhotoApp
if __name__ == "__main__":
    MarsPhotoApp().run()