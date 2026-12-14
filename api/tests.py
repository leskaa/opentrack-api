from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APISimpleTestCase, APITestCase

from api.models import Track


class ApiRootTests(APISimpleTestCase):
    def test_root_exposes_track_collection(self):
        response = self.client.get('/api/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['tracks'], 'http://testserver/api/tracks/')


class TrackApiTests(APITestCase):
    def test_list_preserves_view_count_and_detail_increments_it(self):
        author = get_user_model().objects.create_user(
            username='track-author', email='author@example.com'
        )
        track = Track.objects.create(
            author=author, title='Learn Django', description='A Django track', views=3
        )

        response = self.client.get('/api/tracks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        listed_track, = response.data
        self.assertEqual(listed_track['track_id'], track.pk)
        self.assertEqual(listed_track['views'], 3)
        self.assertEqual(listed_track['author']['username'], 'track-author')
        track.refresh_from_db()
        self.assertEqual(track.views, 3)

        response = self.client.get(f'/api/tracks/{track.pk}/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['views'], 4)
        track.refresh_from_db()
        self.assertEqual(track.views, 4)
