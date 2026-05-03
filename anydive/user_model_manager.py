import os
import time
from hashlib import sha1

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SDO


class UserModelManager:
    USER_NS = Namespace("http://anydive.app/users/")

    def __init__(self, path: str):
        self.g = Graph()
        self.path = path
        self.create_kb_file(self.path)
        self.g.parse(self.path)
        self.g.bind("users", self.USER_NS)
        self.g.bind("schema", SDO)

    def create_kb_file(self, path: str):
        if not os.path.exists(path):
            open(path, "w")

    def create_user(self, name: str, lang: str):
        user_id = sha1((name + str(time.time())).encode("utf-8")).hexdigest()
        user = URIRef(self.USER_NS[user_id])

        self.g.add((user, RDF.type, SDO.Person))
        self.g.add((user, SDO.name, Literal(name)))
        self.g.add((user, SDO.knowsLanguage, Literal(lang)))
        self.g.serialize(destination=self.path)

    def get_user(self) -> URIRef:
        for user, _, _ in self.g.triples((None, RDF.type, SDO.Person)):
            return user
        return None

    def user_exists(self) -> bool:
        return (None, RDF.type, SDO.Person) in self.g

    def add_skill(self, skill: str):
        user = self.get_user()
        if user:
            self.g.add((user, SDO.skills, Literal(skill)))
            self.g.serialize(destination=self.path)

    def add_knows_about(self, object: str):
        user = self.get_user()
        if user:
            self.g.add((user, SDO.knowsAbout, Literal(object)))
            self.g.serialize(destination=self.path)

    def add_likes(self, object: str):
        user = self.get_user()
        if user:
            self.g.add((user, self.USER_NS.likes, Literal(object)))
            self.g.serialize(destination=self.path)

    def add_dislikes(self, object: str):
        user = self.get_user()
        if user:
            self.g.add((user, self.USER_NS.dislikes, Literal(object)))
            self.g.serialize(destination=self.path)
