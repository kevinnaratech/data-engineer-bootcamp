def clean_names(names):
    cleaned_names = []

    for name in names:
        name = name.strip()
        name = name.upper()
        cleaned_names.append(name)

    return cleaned_names

print(clean_names([" andi ", "budi ", " citra"]))