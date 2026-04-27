def test_board_roundtrip(client):
    r = client.post("/boards", json={"name": "Sprint 1"})
    assert r.status_code == 201
    bid = r.json()["id"]

    r = client.get(f"/boards/{bid}")
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Sprint 1"
    assert body["lists"] == []


def test_card_move_demo_scenario(client):
    bid = client.post("/boards", json={"name": "Demo"}).json()["id"]
    todo = client.post(f"/boards/{bid}/lists", json={"name": "TODO"}).json()
    done = client.post(f"/boards/{bid}/lists", json={"name": "DONE"}).json()
    card = client.post(f"/lists/{todo['id']}/cards", json={"title": "Ship demo"}).json()

    r = client.post(f"/cards/{card['id']}/move", json={"target_list_id": done["id"]})
    assert r.status_code == 200

    tree = client.get(f"/boards/{bid}").json()
    done_list = next(l for l in tree["lists"] if l["id"] == done["id"])
    assert any(c["id"] == card["id"] for c in done_list["cards"])


def test_list_cascade_delete(client):
    bid = client.post("/boards", json={"name": "B"}).json()["id"]
    lst = client.post(f"/boards/{bid}/lists", json={"name": "L"}).json()
    client.post(f"/lists/{lst['id']}/cards", json={"title": "c1"})
    client.post(f"/lists/{lst['id']}/cards", json={"title": "c2"})

    r = client.delete(f"/lists/{lst['id']}")
    assert r.status_code == 204

    tree = client.get(f"/boards/{bid}").json()
    assert tree["lists"] == []


def test_cross_board_move_rejected(client):
    b1 = client.post("/boards", json={"name": "B1"}).json()["id"]
    b2 = client.post("/boards", json={"name": "B2"}).json()["id"]
    l1 = client.post(f"/boards/{b1}/lists", json={"name": "L1"}).json()
    l2 = client.post(f"/boards/{b2}/lists", json={"name": "L2"}).json()
    card = client.post(f"/lists/{l1['id']}/cards", json={"title": "c"}).json()

    r = client.post(f"/cards/{card['id']}/move", json={"target_list_id": l2["id"]})
    assert r.status_code == 400


def test_404_on_missing_resources(client):
    assert client.get("/boards/nonexistent").status_code == 404
    assert client.post("/lists/nonexistent/cards", json={"title": "x"}).status_code == 404
    assert client.delete("/cards/nonexistent").status_code == 404


def test_update_card_title_and_description(client):
    bid = client.post("/boards", json={"name": "B"}).json()["id"]
    lst = client.post(f"/boards/{bid}/lists", json={"name": "L"}).json()
    card = client.post(f"/lists/{lst['id']}/cards", json={"title": "old"}).json()

    r = client.put(f"/cards/{card['id']}", json={"title": "new", "description": "added"})
    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "new"
    assert body["description"] == "added"
