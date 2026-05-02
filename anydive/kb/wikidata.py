import requests as rq


class LookupHandler:
    _URL = "https://wd-vectordb.wmcloud.org/item/query/"
    _HEADERS = {
        "Accept": "application/json",
        "User-Agent": "Anydive/1.0 Python-requests",
    }

    @staticmethod
    def lookup(query: str, max_results: int = 5) -> list[dict[str, str]]:
        resp = rq.get(
            LookupHandler._URL,
            params={
                "query": query,
                "K": max_results,
                "lang": "en",
            },
            headers=LookupHandler._HEADERS,
        ).json()

        reranked = sorted(resp, key=lambda x: x["similarity_score"])[::-1]
        return [LookupHandler._get_kv(res) for res in reranked]

    @staticmethod
    def _get_kv(res) -> dict[str, str]:
        return {
            "label": res["QID"],
            "res": f"<http://www.wikidata.org/entity/{res['QID']}>",
        }
