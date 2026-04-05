# part3_api_files.py
# Part 3 Assignment — File I/O, APIs & Exception Handling
# Theme: Product Explorer & Error-Resilient Logger

import requests
from datetime import datetime


# ─────────────────────────────────────────────
# HELPER — Error Logger (used by all tasks below)
# ─────────────────────────────────────────────

# I'm defining the logger up here so every task can call it
# it opens error_log.txt in append mode ('a') so entries build up over multiple runs
# datetime.now().strftime formats the timestamp into something readable like [2025-01-15 14:32:01]

def log_error(context, error_type, message):
    """Write a timestamped error line to error_log.txt."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] ERROR in {context}: {error_type} — {message}\n"
    with open("error_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(entry)
    print(f"  [logged] {entry.strip()}")


# ─────────────────────────────────────────────
# TASK 1 — File Read & Write Basics (6 marks)
# ─────────────────────────────────────────────

print("=" * 55)
print("TASK 1 — File Read & Write Basics")
print("=" * 55)

# Part A — Write
# these are the five lines the assignment told me to write to python_notes.txt
# using write mode 'w' — this creates the file if it doesn't exist, or overwrites it
# encoding="utf-8" is good habit — avoids weird character issues on different OS

notes = [
    "Topic 1: Variables store data. Python is dynamically typed.",
    "Topic 2: Lists are ordered and mutable.",
    "Topic 3: Dictionaries store key-value pairs.",
    "Topic 4: Loops automate repetitive tasks.",
    "Topic 5: Exception handling prevents crashes.",
]

with open("python_notes.txt", "w", encoding="utf-8") as f:
    for line in notes:
        f.write(line + "\n")  # adding \n manually since write() doesn't do it automatically

print("File written successfully.")

# now appending two extra lines using 'a' mode
# 'a' keeps everything already in the file and just adds to the end — doesn't overwrite
extra_notes = [
    "Topic 6: Functions help us reuse code and keep things organised.",
    "Topic 7: Libraries like requests let us interact with the outside world.",
]

with open("python_notes.txt", "a", encoding="utf-8") as f:
    for line in extra_notes:
        f.write(line + "\n")

print("Lines appended.")

# Part B — Read
# reading back what we just wrote, stripping \n from each line using rstrip()
# numbering starts at 1 using enumerate(lines, start=1)
print("\n--- Reading python_notes.txt ---")
with open("python_notes.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()  # readlines() gives a list where each element is one line

for i, line in enumerate(lines, start=1):
    print(f"{i}. {line.rstrip()}")  # rstrip() removes the trailing newline without affecting content

print(f"\nTotal lines in file: {len(lines)}")

# asking for a keyword and searching case-insensitively
# .lower() on both sides means "Python" and "python" both match if I search for "python"
keyword = input("\nEnter a keyword to search for: ").strip()
matched = [line.rstrip() for line in lines if keyword.lower() in line.lower()]

if matched:
    print(f"\nLines containing '{keyword}':")
    for line in matched:
        print(f"  {line}")
else:
    print(f"  No lines found containing '{keyword}'.")


# ─────────────────────────────────────────────
# TASK 2 — API Integration (8 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 55)
print("TASK 2 — API Integration")
print("=" * 55)

# Step 1 — fetch 20 products from DummyJSON
# wrapping every API call in try-except because network calls can fail for many reasons
# I check status_code manually for HTTP errors (like 404) because those aren't Python exceptions
# — the request itself succeeded, the server just said "not found"

def fetch_products():
    """Fetch 20 products and print them in a formatted table."""
    url = "https://dummyjson.com/products?limit=20"
    try:
        # timeout=5 means the call gives up after 5 seconds instead of hanging forever
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            msg = f"HTTP {response.status_code} for {url}"
            print(f"  ✗ HTTP Error: {msg}")
            log_error("fetch_products", "HTTPError", msg)
            return []

        # .json() parses the response body from a JSON string into a Python dict
        data     = response.json()
        products = data["products"]

        # fixed-width column headers using f-string padding
        print(f"\n{'ID':<4} | {'Title':<35} | {'Category':<16} | {'Price':<10} | {'Rating'}")
        print("-" * 4 + "-|-" + "-" * 35 + "-|-" + "-" * 16 + "-|-" + "-" * 10 + "-|-" + "-" * 7)

        for p in products:
            print(f"{p['id']:<4} | {p['title']:<35} | {p['category']:<16} | ${p['price']:<9} | {p['rating']}")

        return products

    except requests.exceptions.ConnectionError:
        # this fires when the network itself fails — no internet, DNS failure, etc.
        print("  ✗ Connection failed. Please check your internet.")
        log_error("fetch_products", "ConnectionError", "No connection could be made — check your internet.")
        return []
    except requests.exceptions.Timeout:
        # fires if the server took longer than the timeout= value to respond
        print("  ✗ Request timed out. Try again later.")
        log_error("fetch_products", "Timeout", "Request timed out after 5 seconds.")
        return []
    except Exception as e:
        # catch-all for anything unexpected I didn't specifically plan for
        print(f"  ✗ Unexpected error: {e}")
        log_error("fetch_products", "Exception", str(e))
        return []


products = fetch_products()

# Step 2 — filter and sort
# list comprehension with a condition to keep only high-rated products
# then sort() with reverse=True puts the most expensive at the top
if products:
    print("\n--- Step 2: Products with rating ≥ 4.5 (sorted by price, high to low) ---")
    high_rated = [p for p in products if p["rating"] >= 4.5]
    high_rated.sort(key=lambda p: p["price"], reverse=True)

    if high_rated:
        for p in high_rated:
            print(f"  {p['title']:<35} | ${p['price']:<9} | Rating: {p['rating']}")
    else:
        print("  No products with rating ≥ 4.5 found.")

# Step 3 — laptops category endpoint
print("\n--- Step 3: Laptops from category endpoint ---")
try:
    laptop_url  = "https://dummyjson.com/products/category/laptops"
    laptop_resp = requests.get(laptop_url, timeout=5)

    if laptop_resp.status_code != 200:
        msg = f"HTTP {laptop_resp.status_code} for {laptop_url}"
        print(f"  ✗ HTTP Error: {msg}")
        log_error("fetch_laptops", "HTTPError", msg)
    else:
        laptops = laptop_resp.json()["products"]
        print(f"  Found {len(laptops)} laptop(s):")
        for laptop in laptops:
            print(f"  {laptop['title']:<40} ${laptop['price']}")

except requests.exceptions.ConnectionError:
    print("  ✗ Connection failed. Please check your internet.")
    log_error("fetch_laptops", "ConnectionError", "No connection could be made.")
except requests.exceptions.Timeout:
    print("  ✗ Request timed out. Try again later.")
    log_error("fetch_laptops", "Timeout", "Request timed out after 5 seconds.")
except Exception as e:
    print(f"  ✗ Unexpected error: {e}")
    log_error("fetch_laptops", "Exception", str(e))

# Step 4 — POST request to simulate creating a product
# DummyJSON is a mock API — it pretends to create it and returns a fake ID
# nothing actually gets saved on the server, which is normal for test APIs
print("\n--- Step 4: POST request to add a new product ---")
new_product = {
    "title":       "My Custom Product",
    "price":       999,
    "category":    "electronics",
    "description": "A product I created via API"
}

try:
    # passing json=new_product automatically sets Content-Type to application/json
    post_resp = requests.post(
        "https://dummyjson.com/products/add",
        json=new_product,
        timeout=5
    )

    if post_resp.status_code not in (200, 201):
        msg = f"HTTP {post_resp.status_code} on POST /products/add"
        print(f"  ✗ HTTP Error: {msg}")
        log_error("add_product", "HTTPError", msg)
    else:
        print("  POST response from server:")
        print(f"  {post_resp.json()}")

except requests.exceptions.ConnectionError:
    print("  ✗ Connection failed. Please check your internet.")
    log_error("add_product", "ConnectionError", "No connection could be made.")
except requests.exceptions.Timeout:
    print("  ✗ Request timed out. Try again later.")
    log_error("add_product", "Timeout", "Request timed out after 5 seconds.")
except Exception as e:
    print(f"  ✗ Unexpected error: {e}")
    log_error("add_product", "Exception", str(e))


# ─────────────────────────────────────────────
# TASK 3 — Exception Handling (7 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 55)
print("TASK 3 — Exception Handling")
print("=" * 55)

# Part A — safe_divide
# instead of crashing the whole program on a bad division, I return a descriptive string
# ZeroDivisionError fires when b is 0, TypeError fires when the types don't support division

def safe_divide(a, b):
    """Divide a by b and return an error string instead of crashing."""
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"

print("\n--- Part A: safe_divide tests ---")
print(f"  safe_divide(10, 2)      = {safe_divide(10, 2)}")
print(f"  safe_divide(10, 0)      = {safe_divide(10, 0)}")
print(f"  safe_divide('ten', 2)   = {safe_divide('ten', 2)}")

# Part B — read_file_safe
# the finally block is the key thing here — it runs no matter what
# whether the file was found or not, "File operation attempt complete." always prints
# that's what makes it useful for cleanup or confirmation logging

def read_file_safe(filename):
    """Read a file safely, printing an error if it doesn't exist."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except FileNotFoundError:
        # FileNotFoundError is more specific than a bare Exception — better practice
        print(f"  Error: File '{filename}' not found.")
        return None
    finally:
        # finally always runs — even if an exception was raised and caught above
        print("  File operation attempt complete.")

print("\n--- Part B: read_file_safe tests ---")
print("Testing 'python_notes.txt' (should succeed):")
content = read_file_safe("python_notes.txt")
if content:
    print(f"  Preview: {content[:60]}...")

print("\nTesting 'ghost_file.txt' (should fail gracefully):")
read_file_safe("ghost_file.txt")

# Part C — already handled above, every requests call has a try-except
print("\n--- Part C: Robust API Calls ---")
print("  All API calls above are wrapped in try-except blocks.")
print("  Catches: ConnectionError, Timeout, and a generic Exception fallback.")

# Part D — input validation loop before making any API call
# I validate first so I'm not wasting a network request on garbage input

print("\n--- Part D: Product Lookup Loop ---")
while True:
    user_input = input("\nEnter a product ID to look up (1–100), or 'quit' to exit: ").strip()

    if user_input.lower() == "quit":
        print("  Exiting product lookup.")
        break

    # isdigit() checks it's a number before I try to convert — avoids ValueError on int()
    if not user_input.isdigit():
        print("  ⚠ Warning: Please enter a whole number between 1 and 100.")
        continue

    product_id = int(user_input)

    if product_id < 1 or product_id > 100:
        print("  ⚠ Warning: ID must be between 1 and 100.")
        continue

    # only reach here if input passed both validations
    try:
        lookup_url  = f"https://dummyjson.com/products/{product_id}"
        lookup_resp = requests.get(lookup_url, timeout=5)

        # 404 is a valid HTTP response, not a Python exception
        # I check status_code directly instead of relying on try-except for this
        if lookup_resp.status_code == 404:
            msg = f"404 Not Found for product ID {product_id}"
            print("  Product not found.")
            log_error("lookup_product", "HTTPError", msg)
        elif lookup_resp.status_code == 200:
            product = lookup_resp.json()
            print(f"  Title : {product['title']}")
            print(f"  Price : ${product['price']}")
        else:
            msg = f"HTTP {lookup_resp.status_code} for product ID {product_id}"
            print(f"  ✗ Unexpected status: {lookup_resp.status_code}")
            log_error("lookup_product", "HTTPError", msg)

    except requests.exceptions.ConnectionError:
        print("  ✗ Connection failed. Please check your internet.")
        log_error("lookup_product", "ConnectionError", "No connection could be made.")
    except requests.exceptions.Timeout:
        print("  ✗ Request timed out. Try again later.")
        log_error("lookup_product", "Timeout", "Request timed out after 5 seconds.")
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        log_error("lookup_product", "Exception", str(e))


# ─────────────────────────────────────────────
# TASK 4 — Logging to File (4 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 55)
print("TASK 4 — Logging to File")
print("=" * 55)

# intentionally triggering two logged entries to prove the logger is working

# Trigger 1 — ConnectionError from a URL that can't possibly exist
# this is the correct way to test ConnectionError — use a genuinely unreachable host
print("\n--- Triggering a ConnectionError (unreachable URL) ---")
try:
    requests.get("https://this-host-does-not-exist-xyz.com/api", timeout=5)
except requests.exceptions.ConnectionError:
    print("  ✗ Connection failed as expected.")
    log_error("fetch_products", "ConnectionError", "No connection could be made to unreachable host.")
except requests.exceptions.Timeout:
    print("  ✗ Timed out.")
    log_error("fetch_products", "Timeout", "Request timed out for unreachable host.")
except Exception as e:
    log_error("fetch_products", "Exception", str(e))

# Trigger 2 — HTTP 404 by requesting product ID 999 which doesn't exist
# importantly this is NOT caught with try-except — I check status_code manually
# because the request itself succeeds, the server just returns 404
print("\n--- Triggering an HTTP 404 (product ID 999 doesn't exist) ---")
try:
    bad_resp = requests.get("https://dummyjson.com/products/999", timeout=5)
    if bad_resp.status_code != 200:
        msg = f"HTTP {bad_resp.status_code} — Not Found for product ID 999"
        print(f"  ✗ {msg}")
        log_error("lookup_product", "HTTPError", msg)
    else:
        print("  Unexpectedly found product 999.")
except requests.exceptions.ConnectionError:
    print("  ✗ Connection failed.")
    log_error("lookup_product", "ConnectionError", "No connection could be made.")
except Exception as e:
    log_error("lookup_product", "Exception", str(e))

# reading and printing the full error_log.txt at the end so it's visible in the output
print("\n--- Contents of error_log.txt ---")
with open("error_log.txt", "r", encoding="utf-8") as log_file:
    print(log_file.read())
