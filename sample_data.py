"""
sample_data.py
--------------
DEMO DATA ONLY.

Every cafe below is FICTIONAL and was created for this academic project.
Names, ratings, prices and locations are NOT verified, NOT real businesses
and NOT fetched from Google Maps or any live source.
The data is stored locally so the project works without internet.
"""


def _cafe(name, location, avg_price, rating, ambience, food, facilities, purposes, description):
    """Small helper that builds one cafe record (lists are stored as comma-separated text)."""
    return {
        "name": name,
        "location": location,
        "avg_price": avg_price,          # approximate cost for one person (Rs.)
        "rating": rating,                # out of 5
        "ambience": ambience,            # one of: Peaceful, Modern, Casual, Outdoor
        "food_categories": ", ".join(food),
        "facilities": ", ".join(facilities),
        "purposes": ", ".join(purposes),
        "description": description,
        "is_demo": 1,
    }


DEMO_CAFES = [
    # ---------------- Jayanagar ----------------
    _cafe("The Quiet Cup", "Jayanagar", 250, 4.4, "Peaceful", ["Coffee", "Tea", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Studying", "Working"],
          "A calm reading-room style cafe with soft music, long wooden tables and fresh filter coffee."),
    _cafe("Bean Bungalow", "Jayanagar", 350, 4.2, "Casual", ["Coffee", "Snacks", "Desserts"],
          ["Wi-Fi", "Parking"], ["Friends Meetup", "Family Outing"],
          "A cosy bungalow-style cafe with comfy sofas, sandwiches and homemade cakes."),
    _cafe("Masala Chai Junction", "Jayanagar", 150, 4.0, "Casual", ["Tea", "Snacks", "Fast Food"],
          ["Parking", "Outdoor Seating"], ["Friends Meetup", "Family Outing"],
          "A lively tea stall style cafe serving masala chai, samosas and quick bites."),
    _cafe("Velvet Crumb Patisserie", "Jayanagar", 450, 4.6, "Peaceful", ["Coffee", "Desserts"],
          ["Wi-Fi", "Outdoor Seating"], ["Date", "Friends Meetup"],
          "Candle-lit patisserie known for cheesecakes, macarons and slow espresso evenings."),
    _cafe("Sunday Study Hub", "Jayanagar", 200, 4.1, "Peaceful", ["Coffee", "Tea", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Studying", "Working"],
          "A quiet budget-friendly hangout with power sockets at every table and silent study corners."),
    # ---------------- Indiranagar ----------------
    _cafe("Copper Kettle Roasters", "Indiranagar", 500, 4.5, "Modern", ["Coffee", "Snacks", "Desserts"],
          ["Wi-Fi", "Charging Points"], ["Working", "Friends Meetup"],
          "A modern specialty coffee roastery with a minimal interior and pour-over brews."),
    _cafe("Rooftop Roast", "Indiranagar", 600, 4.3, "Outdoor", ["Coffee", "Snacks", "Fast Food"],
          ["Outdoor Seating", "Wi-Fi"], ["Friends Meetup", "Date"],
          "An open-air rooftop cafe with city views, loaded fries and cold brews."),
    _cafe("Lantern Lane Cafe", "Indiranagar", 550, 4.7, "Outdoor", ["Coffee", "Desserts"],
          ["Outdoor Seating", "Parking"], ["Date"],
          "A fairy-light courtyard cafe perfect for a quiet evening date with warm desserts."),
    _cafe("Pixel Perk Cafe", "Indiranagar", 400, 4.0, "Modern", ["Coffee", "Fast Food", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Working", "Studying"],
          "A tech-themed cafe with fast internet, standing desks and quick burgers."),
    # ---------------- Koramangala ----------------
    _cafe("Startup Sip", "Koramangala", 450, 4.2, "Modern", ["Coffee", "Snacks"],
          ["Wi-Fi", "Charging Points", "Parking"], ["Working"],
          "A co-working friendly cafe with long tables, strong wifi and meeting corners."),
    _cafe("Garden Gossip Cafe", "Koramangala", 500, 4.4, "Outdoor", ["Tea", "Snacks", "Desserts"],
          ["Outdoor Seating", "Parking", "Wi-Fi"], ["Friends Meetup", "Family Outing"],
          "A green garden cafe with shaded seating, herbal teas and baked treats."),
    _cafe("Burger & Brew Barn", "Koramangala", 380, 3.9, "Casual", ["Fast Food", "Coffee"],
          ["Parking", "Wi-Fi"], ["Friends Meetup", "Family Outing"],
          "A casual barn-style place for burgers, shakes and iced coffee with friends."),
    _cafe("Midnight Mocha", "Koramangala", 420, 4.1, "Casual", ["Coffee", "Desserts", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Friends Meetup", "Studying"],
          "A late-night cafe with mocha specials, brownies and relaxed group seating."),
    # ---------------- Malleshwaram ----------------
    _cafe("Old Town Filter Kaapi", "Malleshwaram", 120, 4.5, "Casual", ["Coffee", "Snacks"],
          ["Parking"], ["Family Outing", "Friends Meetup"],
          "A traditional filter coffee house with crisp dosas and an old-town atmosphere."),
    _cafe("Heritage Tea Room", "Malleshwaram", 300, 4.6, "Peaceful", ["Tea", "Snacks", "Desserts"],
          ["Wi-Fi", "Outdoor Seating"], ["Family Outing", "Date"],
          "A heritage-style tea room with a quiet veranda, many tea blends and tea cakes."),
    _cafe("Jasmine Courtyard Cafe", "Malleshwaram", 350, 4.3, "Outdoor", ["Tea", "Coffee", "Snacks"],
          ["Outdoor Seating", "Parking"], ["Family Outing", "Friends Meetup"],
          "A courtyard cafe surrounded by jasmine plants, ideal for relaxed family mornings."),
    _cafe("Page & Pour", "Malleshwaram", 220, 4.2, "Peaceful", ["Coffee", "Tea"],
          ["Wi-Fi", "Charging Points"], ["Studying", "Working"],
          "A book-lover's cafe with shelves of novels, silent reading corners and good coffee."),
    # ---------------- Rajajinagar ----------------
    _cafe("Cocoa Corner", "Rajajinagar", 280, 4.0, "Casual", ["Desserts", "Coffee", "Fast Food"],
          ["Parking", "Wi-Fi"], ["Family Outing", "Friends Meetup"],
          "A chocolate-themed casual cafe with waffles, hot chocolate and pizza slices."),
    _cafe("Terrace Tales", "Rajajinagar", 400, 4.2, "Outdoor", ["Snacks", "Coffee", "Tea"],
          ["Outdoor Seating", "Wi-Fi", "Parking"], ["Date", "Friends Meetup"],
          "A terrace cafe with string lights, evening snacks and a breezy open seating area."),
    _cafe("Brew Lab 21", "Rajajinagar", 330, 4.1, "Modern", ["Coffee", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Working", "Studying"],
          "A modern coffee lab with brewing workshops, bright interiors and laptop-friendly tables."),
    # ---------------- MG Road ----------------
    _cafe("Metro Brew House", "MG Road", 650, 4.3, "Modern", ["Coffee", "Snacks", "Desserts"],
          ["Wi-Fi", "Charging Points"], ["Working", "Friends Meetup"],
          "A stylish cafe near the metro with glass walls, quick meetings and signature cold brew."),
    _cafe("The Boulevard Cafe", "MG Road", 700, 4.5, "Modern", ["Coffee", "Desserts", "Snacks"],
          ["Wi-Fi", "Outdoor Seating"], ["Date", "Friends Meetup"],
          "An elegant boulevard-side cafe with soft lighting, fine desserts and a relaxed mood."),
    _cafe("Quick Sip Express", "MG Road", 180, 3.8, "Casual", ["Coffee", "Fast Food", "Snacks"],
          ["Wi-Fi", "Charging Points"], ["Working", "Friends Meetup"],
          "A fast grab-and-go cafe for office-goers with cheap coffee, wraps and quick service."),
    _cafe("Skyline Chai Co.", "MG Road", 480, 4.2, "Outdoor", ["Tea", "Snacks"],
          ["Outdoor Seating", "Wi-Fi"], ["Friends Meetup", "Date"],
          "An open-air chai bar with skyline views, kulhad tea and evening snacks."),
    # ---------------- Basavanagudi ----------------
    _cafe("Lalbagh Leaf Cafe", "Basavanagudi", 260, 4.4, "Peaceful", ["Tea", "Coffee", "Snacks"],
          ["Outdoor Seating", "Parking"], ["Family Outing", "Studying"],
          "A peaceful garden-side cafe near the park with green tea, quiet corners and light snacks."),
    _cafe("Temple Street Tiffins & Brews", "Basavanagudi", 160, 4.1, "Casual", ["Coffee", "Snacks", "Fast Food"],
          ["Parking"], ["Family Outing", "Friends Meetup"],
          "A casual family cafe serving south Indian tiffin, filter coffee and fast-food combos."),
    _cafe("Rosewood Dessert Bar", "Basavanagudi", 420, 4.5, "Peaceful", ["Desserts", "Coffee"],
          ["Wi-Fi", "Outdoor Seating"], ["Date", "Friends Meetup"],
          "A rose-themed dessert bar with warm lighting, tiramisu and intimate seating."),
    _cafe("Bookworm Brews", "Basavanagudi", 240, 4.3, "Peaceful", ["Coffee", "Tea", "Snacks"],
          ["Wi-Fi", "Charging Points", "Parking"], ["Studying", "Working"],
          "A silent-zone study cafe with charging points, reading lamps and unlimited filter refills."),
]
