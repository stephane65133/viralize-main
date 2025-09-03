from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from dotenv import load_dotenv

import os
import requests

load_dotenv(".secrets")

def ig_outliers_view(request):
    return render(request, 'outliers/ig_outliers.html')

class InstagramOutliersAPI(APIView):
    def post(self, request):
        ig_usernames = request.data.get('ig_usernames', [])
        ig_limit = int(request.data.get('ig_limit', 0))

        # Ensure ig_usernames parsed as a list, even if received from form post
        if isinstance(ig_usernames, str):
            ig_usernames = ig_usernames.split(',')

        if not isinstance(ig_usernames, list):
            return Response(
                {"error": "ig_usernames must be a list of strings."},
                status=status.HTTP_400_BAD_REQUEST
            )

        url = "https://api.apify.com/v2/acts/xMc5Ga1oCONPmWJIa/run-sync-get-dataset-items"
        payload = {
            "resultsLimit": ig_limit,
            "username": ig_usernames
        }
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {os.environ.get("APIFY_API_KEY")}'
        }

        response = requests.post(url, headers=headers, json=payload)

        try:
            reels = response.json()
        except ValueError:
            return Response({"error": "Failed to parse JSON response."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if not isinstance(reels, list):
            return Response({"error": "Unexpected API response format."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        result = [
            {
                "ownerUsername": item.get("ownerUsername"),
                "caption": item.get("caption"),
                "url": item.get("url"),
                "media_url": item.get("videoUrl"),
                "videoPlayCount": item.get("videoPlayCount", 0),
                "views_multiplier": item.get("videoPlayCount", 0) / (sum(x.get("videoPlayCount", 1) for x in reels) / len(reels) if reels and sum(x.get("videoPlayCount", 0) for x in reels) > 0 else 1),
                "likes_multiplier": item.get("likesCount", 0) / (sum(x.get("likesCount", 1) for x in reels) / len(reels) if reels and sum(x.get("likesCount", 0) for x in reels) > 0 else 1),
                "comments_multiplier": item.get("commentsCount", 0) / (sum(x.get("commentsCount", 1) for x in reels) / len(reels) if reels and sum(x.get("commentsCount", 0) for x in reels) > 0 else 1)
            }
            for item in reels
            # if isinstance(item, dict) and item.get("videoPlayCount", 0) > 2 * (sum(x.get("videoPlayCount", 0) for x in reels) / len(reels) if reels else 0)
        ]

        # Check the request headers or other indicators to determine response format
        if 'hx-request' in request.headers:
            # Return an HTML response for HTMX
            html_content = '<ul>'
            csrf_token = get_token(request)
            for item in result:
                html_content += (
                    '<li class="border border-gray-300 mb-4 p-4 bg-gray-100">'
                    f'<strong class="text-lg">{item["ownerUsername"]}</strong>:<br>'
                    f'<a href="{item["url"]}" class="text-blue-600 hover:underline">{item["url"]}</a><br>'
                    f'<a href="{item["media_url"]}" class="text-blue-600 hover:underline">{item["media_url"]}</a><br>'
                    f'Views: {item["videoPlayCount"]}<br>'
                    f'Views Multiplier: {item["views_multiplier"]:.2f}<br>'
                    f'Likes Multiplier: {item["likes_multiplier"]:.2f}<br>'
                    f'Comments Multiplier: {item["comments_multiplier"]:.2f}<br>'
                    '<form method="post" action="/ig-outliers/transcribe-reel/" class="mt-2">'
                    f'<input type="hidden" name="media_url" value="{item["media_url"]}" />'
                    f'<input type="hidden" name="csrfmiddlewaretoken" value="{csrf_token}" />'
                    '<button type="submit" '
                    'class="inline-block px-4 py-2 bg-blue-500 text-white font-semibold rounded-lg hover:bg-green-600">'
                    'Transcribe Reel</button>'
                    '</form>'
                    '</li><br>'
                )
            html_content += '</ul>'
            print(html_content)
            return HttpResponse(html_content)

        return Response(result, status=status.HTTP_200_OK)
