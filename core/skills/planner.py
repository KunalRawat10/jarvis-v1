"""
Semantic Skill Planner

Chooses the most relevant skill
using semantic similarity.
"""

import numpy as np

from core.memory.embeddings import embedding_engine
from core.skills.registry import registry


class SkillPlanner:

    def __init__(self):

        self.skill_vectors = {}

    def build(self):
        """
        Build embeddings for every registered skill.
        """

        self.skill_vectors.clear()

        for skill in registry.all_skills():

            vector = embedding_engine.encode(
                skill.description
            )

            self.skill_vectors[skill] = vector

        print(
            f"Indexed {len(self.skill_vectors)} skills."
        )

    def plan(
        self,
        prompt: str,
    ):

        if not self.skill_vectors:

            self.build()

        query_vector = embedding_engine.encode(
            prompt
        )

        best_skill = None
        best_score = -1.0

        for skill, vector in self.skill_vectors.items():

            score = float(

                np.dot(
                    query_vector,
                    vector,
                )

            )

            if score > best_score:

                best_score = score

                best_skill = skill

        return best_skill, best_score


skill_planner = SkillPlanner()