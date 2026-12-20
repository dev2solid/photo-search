"""Run with python test_search.py. Only temporary files are indexed."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
from streamlit.testing.v1 import AppTest

import library as lib


def samples(folder):
    image = Image.new("RGB", (400, 400), "white")
    draw = ImageDraw.Draw(image)
    draw.ellipse((35, 35, 365, 365), fill="red")
    image.save(folder / "01.JPG")
    image = Image.new("RGB", (400, 400), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((50, 50, 350, 350), fill="blue")
    image.save(folder / "02.jpeg")
    image = Image.new("RGB", (400, 400), "orange")
    draw = ImageDraw.Draw(image)
    draw.ellipse((145, 115, 255, 225), fill="yellow")
    draw.rectangle((0, 196, 400, 400), fill="#22597a")
    for y in range(200, 340, 6):
        w = (y * 17) % 50
        draw.line((200-w, y, 200+w, y), fill="gold", width=3)
    draw.polygon([(0, 300), (400, 380), (400, 400), (0, 400)], fill="tan")
    image.save(folder / "03.png")
    (folder / "nested").mkdir()
    image = Image.new("RGB", (400, 400), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((178, 260, 222, 376), fill="brown")
    for y in (15, 90, 165):
        draw.polygon([(200, y), (70, y+150), (330, y+150)], fill="green")
    image.save(folder / "nested/04.webp")


def run(root):
    lib.PHOTOS = root / "photos"
    lib.DB = root / "test.sqlite"
    lib.PHOTOS.mkdir()
    samples(lib.PHOTOS)
    app = AppTest.from_file(str(lib.ROOT / "app.py"), default_timeout=180).run()
    app.button[0].click().run()
    assert not app.exception and lib.count() == 4
    app.text_input[0].set_value("sunset on the beach").run()
    assert not app.exception and len(app.expander) == 4
    assert app.code[0].value.endswith("03.png")
    for query, expected in zip(["red circle", "blue square", "sunset on the beach",
                                "a green pine tree"], ["01.JPG", "02.jpeg", "03.png", "04.webp"]):
        matches = lib.search(query)
        print(query, [(p.name, round(s, 3)) for p, s in matches], flush=True)
        assert matches[0][0].name == expected
    assert lib.index()["reused"] == 4
    (lib.PHOTOS / "01.JPG").unlink()
    Image.new("RGB", (32, 32)).save(lib.PHOTOS / "02.jpeg")
    (lib.PHOTOS / "broken.jpg").write_bytes(b"bad")
    assert lib.index() == dict(encoded=1, reused=2, removed=1, skipped=["broken.jpg"])
    for i in range(10):
        Image.new("RGB", (32, 32)).save(lib.PHOTOS / f"extra{i}.png")
    assert lib.index()["encoded"] == 10
    assert len(lib.search("tree")) == 12
    print("Passed")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        run(Path(directory))
