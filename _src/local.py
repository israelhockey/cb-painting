# Researched local facts per city. Only confirmed facts; anything unconfirmed falls back to general advice.
CS = "https://city-stats.com/texas/{}/housing"

HOUSING = {  # median year built, owner-occupied %, single-family %, housing units  (Census ACS 2023 via city-stats.com)
    "trophy-club": (2000, 89.1, 94.6, 4923),
    "roanoke": (2007, 55.7, 50.8, 4287),
    "westlake": (2010, 97.8, 100.0, 510),
    "southlake": (1997, 95.5, 95.6, 9782),
    "keller": (1999, 81.9, 88.2, 16428),
    "colleyville": (1994, 95.6, 98.6, 9549),
    "grapevine": (1992, 51.9, 56.6, 22676),
    "fort-worth": (1992, 56.8, 67.7, 365229),
    "north-richland-hills": (1986, 64.1, 71.9, 28594),
    "haslet": (2006, 92.4, 98.6, 991),
    "northlake": (2014, 55.5, 53.5, 2483),
    "argyle": (1997, 91.2, 98.6, 1742),
    "flower-mound": (1997, 82.3, 86.6, 28479),
    "bedford": (1983, 51.5, 60.3, 21600),
    "watauga": (1984, 80.4, 97.1, 8193),
}

WATER = {
    "trophy-club": ("Trophy Club is on a twice-weekly lawn watering schedule year-round, with no watering on Mondays and no sprinkler watering between 10 a.m. and 6 p.m.",
                    "https://tcmud1.specialdistrict.org/watering-schedule", "Trophy Club MUD 1 watering schedule"),
    "keller": ("Keller keeps a twice-weekly watering schedule year-round. Homes with even-numbered addresses water on Wednesdays and Saturdays, and odd-numbered addresses have their own assigned days. Sprinkler watering between 10 a.m. and 6 p.m. is not allowed, even on your days.",
               "https://www.cityofkeller.com/services/utility-billing/water-wastewater-drainage-billing/water-restrictions", "City of Keller water restrictions"),
    "fort-worth": ("Fort Worth homes water twice a week on assigned days: addresses ending in 0, 2, 4, 6 or 8 on Wednesday and Saturday, and addresses ending in 1, 3, 5, 7 or 9 on Thursday and Sunday. Mondays are off, and sprinklers can't run between 10 a.m. and 6 p.m.",
                   "https://fortworthtexas.gov/departments/water/savefwwater/irrigation", "Fort Worth Water irrigation rules"),
    "roanoke": ("Roanoke buys its water from Fort Worth and follows a twice-a-week watering schedule year-round. Sprinkler watering between 10 a.m. and 6 p.m. is not allowed.",
                "https://roanoketexas.gov/448/Watering-Restrictions", "City of Roanoke watering restrictions"),
    "southlake": ("Southlake has a permanent twice-a-week watering schedule based on your address, and sprinkler watering is limited to between 6 p.m. and 10 a.m.",
                  "https://mysouthlakenews.com/tag/when-to-water", "City of Southlake (MySouthlakeNews)"),
    "grapevine": ("Grapevine prohibits system-based lawn watering between 10 a.m. and 6 p.m. year-round.",
                  "https://communityimpact.com/dallas-fort-worth/news/tarrant-regional-water-district-lifts-watering-restrictions/", "Community Impact"),
    "colleyville": ("Colleyville prohibits system-based lawn watering between 10 a.m. and 6 p.m. year-round.",
                    "https://communityimpact.com/dallas-fort-worth/news/tarrant-regional-water-district-lifts-watering-restrictions/", "Community Impact"),
    "westlake": ("Westlake prohibits system-based lawn watering between 10 a.m. and 6 p.m. year-round.",
                 "https://communityimpact.com/dallas-fort-worth/news/tarrant-regional-water-district-lifts-watering-restrictions/", "Community Impact"),
}

FENCE_RULES = {
    "trophy-club": ("Trophy Club's zoning code says a permit is not required to maintain a fence that doesn't front or face a street or right-of-way. Staining or sealing a backyard fence falls in that category. Street-facing fences and new fences have their own rules.",
                    "https://www.zoneomics.com/code/trophy-club-TX/chapter_7", "Trophy Club Code § 14.02.351"),
    "keller": ("In Keller, every new fence, and any replacement of 8 linear feet or more of an existing fence, needs a fence permit. Replacement permits have no fee. Staining doesn't need one, but if we find rotted sections worth replacing, a longer repair may.",
               "https://cityofkeller.com/services/code-compliance/fence-regulations", "City of Keller fence regulations"),
}

def age(c):
    return 2026 - HOUSING[c][0]
