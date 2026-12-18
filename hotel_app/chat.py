FAQS = {
    "check-in": "Our check-in time is 12:00 PM. Please have a valid government-issued identity document ready at arrival.",
    "check-out": "Our check-out time is 11:00 AM. If you need a later departure, please ask the front desk; late check-out is subject to availability.",
    "wifi": "Complimentary Wi-Fi is available for registered hotel guests.",
    "restaurant": "The hotel features an in-house restaurant. Restaurant operating hours are sample demo information and should be confirmed with reception.",
    "parking": "On-site parking is subject to availability. Please mention your parking requirement when making your reservation.",
    "location": "Grand Horizon Hotel is a fictional demonstration property located in Hyderabad.",
    "room service": "Room service is available in this demo hotel. Specific menu items and timings are not yet configured.",
    "price": "Our sample nightly rates are Standard ₹2,000, Deluxe ₹3,000, Premium ₹4,500 and Suite ₹7,000, before applicable taxes.",
    "children": "Room capacity depends on the selected room category. Please provide the total number of guests during booking.",
    "cancellation": "Use the My Reservation section to find a booking with its reference and email. The demo allows immediate cancellation of confirmed bookings."
}
def answer_faq(message):
    text = message.lower()
    for keyword, answer in FAQS.items():
        if keyword in text:
            return answer
    return ("I'd be happy to help. I can assist with room categories and rates, reservations, "
            "availability, check-in and check-out, Wi-Fi, restaurant, parking, room service, "
            "booking lookup and cancellation. For a question outside these topics, please contact reception.")
