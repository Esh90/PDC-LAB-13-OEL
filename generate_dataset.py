import csv, random

categories = ["Electronics", "Books", "Clothing", "Sports", "Home & Kitchen", "Toys", "Beauty", "Automotive"]
brands = {
    "Electronics": ["Samsung", "Apple", "Sony", "LG", "Dell"],
    "Books": ["Penguin", "HarperCollins", "Oxford", "Cambridge", "Random House"],
    "Clothing": ["Nike", "Adidas", "Zara", "H&M", "Levi's"],
    "Sports": ["Nike", "Adidas", "Under Armour", "Puma", "Reebok"],
    "Home & Kitchen": ["Philips", "Tefal", "Bosch", "KitchenAid", "Cuisinart"],
    "Toys": ["LEGO", "Hasbro", "Mattel", "Fisher-Price", "Playmobil"],
    "Beauty": ["L'Oreal", "Nivea", "Dove", "Olay", "Neutrogena"],
    "Automotive": ["Bosch", "3M", "Michelin", "Castrol", "Meguiar's"]
}
adjectives = ["Premium", "Ultra", "Smart", "Pro", "Advanced", "Deluxe", "Essential", "Classic"]
nouns = {
    "Electronics": ["Laptop", "Smartphone", "Tablet", "Headphones", "Camera", "Smart TV", "Speaker", "Charger"],
    "Books": ["Novel", "Textbook", "Guide", "Handbook", "Encyclopedia", "Journal", "Biography", "Anthology"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Hoodie", "Dress", "Shorts", "Cap"],
    "Sports": ["Running Shoes", "Yoga Mat", "Dumbbell", "Resistance Band", "Water Bottle", "Backpack", "Helmet", "Gloves"],
    "Home & Kitchen": ["Blender", "Coffee Maker", "Toaster", "Air Fryer", "Rice Cooker", "Kettle", "Microwave", "Pan Set"],
    "Toys": ["Building Set", "Action Figure", "Board Game", "Puzzle", "RC Car", "Doll", "Train Set", "Science Kit"],
    "Beauty": ["Moisturizer", "Shampoo", "Conditioner", "Serum", "Sunscreen", "Face Wash", "Toner", "Lipstick"],
    "Automotive": ["Car Wax", "Motor Oil", "Tire Inflator", "Dash Cam", "Car Vacuum", "Jump Starter", "Floor Mats", "Phone Holder"]
}
descriptions = [
    "High quality product designed for everyday use with long-lasting durability and reliability.",
    "Award-winning design trusted by millions of customers worldwide for its superior performance.",
    "Eco-friendly and sustainable materials delivering excellent performance in any environment.",
    "Perfect gift for all ages featuring easy setup and highly intuitive controls for everyone.",
    "Industry-leading technology packed into a compact and lightweight form for maximum portability.",
    "Best-in-class performance combined with a sleek modern design that stands out anywhere.",
    "Versatile and multi-functional product ideal for both home use and professional applications.",
    "Backed by a 2-year manufacturer warranty and dedicated 24/7 customer support worldwide.",
    "Engineered for peak efficiency with advanced materials and cutting-edge manufacturing techniques.",
    "Trusted by professionals and enthusiasts alike for consistent quality and outstanding results."
]
tags_pool = ["sale", "new arrival", "bestseller", "trending", "limited edition", "eco-friendly", "premium", "budget-friendly"]

random.seed(42)
rows = []
for i in range(1, 1001):
    cat = random.choice(categories)
    brand = random.choice(brands[cat])
    noun = random.choice(nouns[cat])
    adj = random.choice(adjectives)
    title = f"{brand} {adj} {noun}"
    price = round(random.uniform(5.99, 1499.99), 2)
    rating = round(random.uniform(1.0, 5.0), 1)
    stock = random.randint(0, 500)
    desc = random.choice(descriptions)
    tags = " | ".join(random.sample(tags_pool, k=random.randint(1, 3)))
    rows.append([i, title, cat, brand, price, rating, stock, desc, tags])

with open("/home/rvfpga/ecommerce_products.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "title", "category", "brand", "price", "rating", "stock", "description", "tags"])
    writer.writerows(rows)

print(f"Dataset generated: {len(rows)} products saved to PDC-Lab-13-OEL/ecommerce_products.csv")