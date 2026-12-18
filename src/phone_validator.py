
import phonenumbers

def normalize_phone(value):
    if value is None:
        return None

    raw = str(value).strip()

    if not raw:
        return None

    try:
        number = phonenumbers.parse(raw, "EG")

        if not phonenumbers.is_valid_number(number):
            return None

        return phonenumbers.format_number(
            number,
            phonenumbers.PhoneNumberFormat.E164
        )

    except phonenumbers.NumberParseException:
        return None

