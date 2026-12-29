from app.models import LeadScoreRequest  # Import the validated request model for message fields
from app.scoring import ScoreResult  # Import the deterministic scoring result type

def bedroom_label_en(bedrooms: int) -> str:  # Build the English bedroom label
    if bedrooms == 0:  # Check the studio case first
        return "studio"  # Return the English studio label
    return f"{bedrooms}-bedroom"  # Return labels such as 1-bedroom or 2-bedroom

def bedroom_label_ar(bedrooms: int) -> str:  # Build the Arabic bedroom label
    if bedrooms == 0:  # Check the studio case first
        return "استوديو"  # Return the Arabic studio label
    if bedrooms == 1:  # Check the one bedroom case
        return "غرفة نوم واحدة"  # Return the Arabic one bedroom label
    if bedrooms == 2:  # Check the two bedroom case
        return "غرفتي نوم"  # Return the Arabic two bedroom label
    if bedrooms <= 10:  # Check the three to ten bedroom range
        return f"{bedrooms} غرف نوم"  # Return the Arabic label for three to ten bedrooms
    return f"{bedrooms} غرفة نوم"  # Return the Arabic label for eleven or more bedrooms

def build_messages(request: LeadScoreRequest, result: ScoreResult) -> tuple[str, str]:  # Build English and Arabic messages
    bedrooms_en = bedroom_label_en(request.bedrooms)  # Build the English bedroom label once
    bedrooms_ar = bedroom_label_ar(request.bedrooms)  # Build the Arabic bedroom label once
    budget = f"{request.budget_aed:,}"  # Format the AED budget with thousand separators
    if result.band == "Hot":  # Check the Hot band first
        message_en = f"Thanks for your interest in {request.location}. Your {bedrooms_en} request with a budget of AED {budget} is a strong match. Our team will contact you shortly."  # Build the Hot English message
        message_ar = f"شكرًا لاهتمامك بمنطقة {request.location}. طلبك: {bedrooms_ar}، بميزانية {budget} درهم، يعد تطابقًا قويًا. سيتواصل معك فريقنا قريبًا."  # Build the Hot Arabic message
    elif result.band == "Warm":  # Check the Warm band second
        message_en = f"Thanks for your interest in {request.location}. We found possible options for your {bedrooms_en} request with a budget of AED {budget}. A consultant will review your request and share suitable next steps."  # Build the Warm English message
        message_ar = f"شكرًا لاهتمامك بمنطقة {request.location}. وجدنا خيارات محتملة لطلبك: {bedrooms_ar}، بميزانية {budget} درهم. سيراجع مستشار طلبك ويشاركك الخطوات المناسبة."  # Build the Warm Arabic message
    else:  # Handle the Cold band last
        message_en = f"Thanks for your interest in {request.location}. We have recorded your {bedrooms_en} request with a budget of AED {budget}. We will review available options and update you."  # Build the Cold English message
        message_ar = f"شكرًا لاهتمامك بمنطقة {request.location}. تم تسجيل طلبك: {bedrooms_ar}، بميزانية {budget} درهم. سنراجع الخيارات المتاحة ونوافيك بالمستجدات."  # Build the Cold Arabic message
    if result.needs_human:  # Check whether human location verification is required
        message_en = f"{message_en} A specialist will verify the location before confirming options."  # Append the English human review sentence
        message_ar = f"{message_ar} سيتحقق مختص من الموقع قبل تأكيد الخيارات."  # Append the Arabic human review sentence
    return message_en, message_ar  # Return English first and Arabic second