from homeassistant.setup import async_setup_component
from homeassistant.config_entries import SOURCE_USER
from pytest_homeassistant_custom_component.common import MockUser

async def rein(hass):
    await async_setup_component(hass, "http", {})
    r = await hass.config_entries.flow.async_init("heldenhaus", context={"source": SOURCE_USER}); assert r["type"] == "form"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {}); assert r["type"] == "create_entry"
    await hass.async_block_till_done(); return r["result"]

async def kunde(hass, hass_ws_client, name):
    u = MockUser(name=name).add_to_hass(hass)  # kein Admin
    cred = await hass.auth.async_create_refresh_token(u, "https://x/")
    return await hass_ws_client(hass, hass.auth.async_create_access_token(cred))

async def antwort(c, i):
    while True:
        m = await c.receive_json()
        if m["id"] == i and m["type"] == "result": return m

async def test_zwei_handys(hass, hass_ws_client, hass_storage):
    entry = await rein(hass)
    a, b = await kunde(hass, hass_ws_client, "Anton"), await kunde(hass, hass_ws_client, "Berta")
    await a.send_json({"id": 1, "type": "heldenhaus/subscribe"}); assert (await a.receive_json())["success"]; assert (await a.receive_json())["event"]["me"] is None
    await b.send_json({"id": 1, "type": "heldenhaus/subscribe"}); await b.receive_json(); await b.receive_json()
    async def op(c, i, **d):
        await c.send_json({"id": i, "type": "heldenhaus/op", "data": {"op_id": f"{id(c)}{i}", **d}}); return await antwort(c, i)
    assert (await op(a, 2, op="join", name="Anton", icon="x"))["success"]; assert (await op(b, 2, op="join", name="Berta", icon="y"))["success"]
    assert (await op(a, 3, op="starter", ids=["saugen", "trockner"]))["result"]["added"] == 2
    await hass.services.async_call("heldenhaus", "quest_oeffnen", {"name": "trockner leeren"}, blocking=True)
    s = hass.states.get("sensor.heldenhaus_offene_quests"); assert s.state == "2", s
    q = next(t for t in hass.data["heldenhaus"].view("")["tasks"] if t["name"] == "Trockner leeren")
    assert (await op(b, 3, op="done", task=q["id"], due=q["due"]))["result"]["points"] == 10
    r = await op(a, 4, op="done", task=q["id"], due=q["due"]); assert not r["success"] and "Berta war schneller" in r["error"]["message"]
    await hass.async_block_till_done()
    assert hass.states.get("sensor.heldenhaus_stufe_berta").attributes["punkte"] == 10
    assert hass.states.get("sensor.heldenhaus_stufe_anton").attributes["punkte"] == 0
    assert len(hass_storage["heldenhaus"]["data"]["heroes"]) == 2
    assert await hass.config_entries.async_reload(entry.entry_id); await hass.async_block_till_done()
    assert hass.states.get("sensor.heldenhaus_stufe_berta").attributes["gold"] == 5
    assert (await op(b, 4, op="hero", name="Berta", icon="z"))["success"]
    assert (await op(a, 9, op="reset", scope="alles"))["success"]; await hass.async_block_till_done()
    assert hass.states.get("sensor.heldenhaus_stufe_anton") is None and hass.states.get("sensor.heldenhaus_stufe_berta") is None
    assert (await op(b, 9, op="join", name="Berta", icon="y"))["success"]; await hass.async_block_till_done()
    assert hass.states.get("sensor.heldenhaus_stufe_berta").attributes["gold"] == 0
    assert (await op(a, 10, op="unreset"))["success"]; await hass.async_block_till_done()
    assert hass.states.get("sensor.heldenhaus_stufe_berta").attributes["gold"] == 5 and hass.states.get("sensor.heldenhaus_stufe_anton")
