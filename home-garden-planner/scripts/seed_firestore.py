# Copyright 2026 Google LLC
# Seed script for Firestore crops collection

from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-04-5e8442c45587"

# Seed data for home garden crops
INITIAL_CROPS = [
    {
        "crop_id": "tomato",
        "name": "Tomato (Roma / Cherry)",
        "category": "Vegetable",
        "sun_requirement": "Full Sun (6-8+ hrs/day)",
        "water_need": "1-2 inches/week",
        "days_to_harvest": 75,
        "frost_tolerant": False,
        "plants_per_sqft": 1.0,
        "companion_plants": ["basil", "marigold", "garlic"],
        "notes": "Tender annual. Needs staking or cages for high yield."
    },
    {
        "crop_id": "basil",
        "name": "Sweet Italian Basil",
        "category": "Herb",
        "sun_requirement": "Full Sun to Partial Shade",
        "water_need": "Keep soil consistently moist",
        "days_to_harvest": 55,
        "frost_tolerant": False,
        "plants_per_sqft": 4.0,
        "companion_plants": ["tomato", "pepper"],
        "notes": "Excellent companion to tomatoes; deters common garden pests."
    },
    {
        "crop_id": "carrot",
        "name": "Nantes Carrot",
        "category": "Vegetable",
        "sun_requirement": "Full Sun (6 hrs/day)",
        "water_need": "Keep moist until germination",
        "days_to_harvest": 70,
        "frost_tolerant": True,
        "plants_per_sqft": 16.0,
        "companion_plants": ["lettuce", "radish", "chives"],
        "notes": "Needs deep, loose, stone-free soil for straight root growth."
    },
    {
        "crop_id": "zucchini",
        "name": "Black Beauty Zucchini",
        "category": "Vegetable",
        "sun_requirement": "Full Sun (6-8 hrs/day)",
        "water_need": "1 inch/week",
        "days_to_harvest": 50,
        "frost_tolerant": False,
        "plants_per_sqft": 0.25,
        "companion_plants": ["nasturtium", "corn", "radish"],
        "notes": "Heavy producer. Single plant takes ~3-4 sq ft."
    },
    {
        "crop_id": "pepper",
        "name": "Bell Pepper / Jalapeño",
        "category": "Vegetable",
        "sun_requirement": "Full Sun (6-8 hrs/day)",
        "water_need": "Moderate, well-drained",
        "days_to_harvest": 75,
        "frost_tolerant": False,
        "plants_per_sqft": 1.0,
        "companion_plants": ["basil", "onion", "spinach"],
        "notes": "Loves warm weather. Harvest green or allow to ripen to red."
    },
]


def seed_firestore():
    db = firestore.Client(project=PROJECT_ID)
    collection_ref = db.collection("crops")

    print(f"Seeding crops collection in Firestore project: '{PROJECT_ID}'...")
    for crop in INITIAL_CROPS:
        doc_ref = collection_ref.document(crop["crop_id"])
        doc_ref.set(crop)
        print(f"  [+] Seeded crop document: '{crop['crop_id']}' -> {crop['name']}")

    print("✅ Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed_firestore()
