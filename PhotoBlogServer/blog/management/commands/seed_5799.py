# QODER-ADD (FN3 step 5): seed the hosted DB with the real 5799 webcam detections.
#
# db.sqlite3 and media/ stay out of git (.gitignore), so a fresh clone — e.g. the
# PythonAnywhere deploy — starts empty.  This command loads
# blog/fixtures/seed_5799.json (54 posts recorded on 2026-11-26 with the owner tag
# "5799", local image_id 6..59) and copies the bundled JPEGs from
# blog/fixtures/seed_5799_media/ into MEDIA_ROOT.  No bus.jpg, no synthetic frames.
#
#     python manage.py seed_5799                          # author = fixture default (admin)
#     python manage.py seed_5799 --author admin
#     python manage.py seed_5799 --dry-run                # report only, write nothing
#
# Idempotent: rows are matched on (author, title, image), so re-running only adds
# what is missing and never duplicates.  created_date is restored through
# queryset.update() because auto_now_add would otherwise overwrite it on insert.

import json
import shutil
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_datetime

from blog.models import Post

FIXTURE_DIR = Path(__file__).resolve().parents[2] / 'fixtures'
DEFAULT_JSON = FIXTURE_DIR / 'seed_5799.json'


class Command(BaseCommand):
    help = 'Seed the 5799 webcam posts (JSON fixture + bundled media) into the DB.'

    def add_arguments(self, parser):
        parser.add_argument('--json', default=str(DEFAULT_JSON),
                            help='path to seed_5799.json (default: blog/fixtures/)')
        parser.add_argument('--author', default=None,
                            help='username to own the posts (default: fixture value)')
        parser.add_argument('--dry-run', action='store_true',
                            help='print the plan without touching DB or MEDIA_ROOT')

    def handle(self, *args, **opts):
        fixture_path = Path(opts['json'])
        if not fixture_path.is_file():
            raise CommandError('fixture not found: %s' % fixture_path)
        data = json.loads(fixture_path.read_text(encoding='utf-8'))

        username = opts['author'] or data.get('author_username') or 'admin'
        posts = data.get('posts') or []
        if not posts:
            raise CommandError('fixture has no posts: %s' % fixture_path)
        if opts['dry_run']:
            self.stdout.write('[dry-run] author=%s posts=%d media=%s'
                              % (username, len(posts), fixture_path.parent / 'seed_5799_media'))
            for item in posts[:5]:
                self.stdout.write('  would ensure: %s | %s'
                                  % (item['title'], item['image']))
            return

        User = get_user_model()
        author, created = User.objects.get_or_create(
            username=username,
            defaults={'email': '%s@localhost' % username, 'is_staff': False},
        )
        if created:
            author.set_unusable_password()
            author.save(update_fields=['password'])
            self.stdout.write('created user %r (unusable password — set one in PA if needed)'
                              % username)
        else:
            self.stdout.write('using existing user %r' % username)

        media_root = Path(settings.MEDIA_ROOT)
        src_root = fixture_path.parent / 'seed_5799_media'
        n_new = n_hit = n_media = 0

        for item in posts:
            img_rel = item['image']
            dst = media_root / img_rel
            src = src_root / img_rel
            if not dst.exists():
                if not src.is_file():
                    raise CommandError('bundled image missing: %s' % src)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
                n_media += 1

            post, created = Post.objects.get_or_create(
                author=author, title=item['title'], image=img_rel,
                defaults={'text': item.get('text', '')},
            )
            if not created:
                n_hit += 1
                continue
            fields = {}
            created_dt = parse_datetime(item['created_date'])
            if created_dt:
                fields['created_date'] = created_dt
            published = parse_datetime(item.get('published_date') or '')
            if published:
                fields['published_date'] = published
            if fields:
                Post.objects.filter(pk=post.pk).update(**fields)
            n_new += 1

        self.stdout.write(self.style.SUCCESS(
            'seed_5799: created=%d existing=%d media_copied=%d (author=%s, media_root=%s)'
            % (n_new, n_hit, n_media, username, media_root)))