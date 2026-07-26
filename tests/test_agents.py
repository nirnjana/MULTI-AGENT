from app.agents import detect_sentiment, route, route_many


def test_routes_refund_to_billing():
    assert route("I need a refund for my payment").name == "billing"


def test_routes_login_error_to_technical():
    assert route("There is an error when I login").name == "technical"


def test_routes_unknown_question_to_faq():
    assert route("What are your opening hours?").name == "faq"


def test_routes_mixed_issue_to_multiple_agents():
    names = [agent.name for agent in route_many("I paid but Premium is locked and login shows an error")]
    assert "billing" in names
    assert "technical" in names


def test_negative_sentiment_adds_complaint_agent():
    assert detect_sentiment("This service is terrible and I am frustrated") == "negative"
    assert "complaint" in [agent.name for agent in route_many("This service is terrible and I am frustrated")]
