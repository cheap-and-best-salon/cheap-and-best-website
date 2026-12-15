"""Services, categories, reviews and bridal packages stored in Supabase.

The main website only READS them:
  * managed = False   -> Django never creates or changes these tables
  * ReadOnlyModel     -> save / create / update / delete are switched off in code
Adding, editing and deleting is done only from the admin dashboard project.
"""
from django.db import models

READ_ONLY_MESSAGE = "The main website can only read content. Edit it from the admin dashboard."


class ReadOnlyQuerySet(models.QuerySet):
    def _read_only(self, *args, **kwargs):
        raise PermissionError(READ_ONLY_MESSAGE)

    create = get_or_create = update_or_create = _read_only
    bulk_create = bulk_update = update = delete = _read_only


class ReadOnlyModel(models.Model):
    objects = ReadOnlyQuerySet.as_manager()

    def save(self, *args, **kwargs):
        raise PermissionError(READ_ONLY_MESSAGE)

    def delete(self, *args, **kwargs):
        raise PermissionError(READ_ONLY_MESSAGE)

    class Meta:
        abstract = True


class ServiceCategory(ReadOnlyModel):
    slug = models.SlugField(unique=True)
    name_en = models.TextField()
    name_ta = models.TextField(blank=True)
    heading_en = models.TextField(blank=True)
    heading_ta = models.TextField(blank=True)
    desc_en = models.TextField(blank=True)
    desc_ta = models.TextField(blank=True)
    image_url = models.TextField(blank=True)
    image_alt = models.TextField(blank=True)
    image_position = models.TextField(blank=True)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "service_categories"
        ordering = ["sort_order", "id"]


class Service(ReadOnlyModel):
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.DO_NOTHING,
                                 db_column="category_id", related_name="services")
    name_en = models.TextField()
    name_ta = models.TextField(blank=True)
    desc_en = models.TextField(blank=True)
    desc_ta = models.TextField(blank=True)
    icon = models.TextField(blank=True)
    image_url = models.TextField(blank=True)
    image_alt = models.TextField(blank=True)
    image_position = models.TextField(blank=True)
    in_ticker = models.BooleanField(default=False)
    ticker_order = models.IntegerField(default=0)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "services"
        ordering = ["sort_order", "id"]


class Review(ReadOnlyModel):
    page = models.TextField()            # 'home' or 'bridal'
    customer_name = models.TextField()
    text_en = models.TextField()
    text_ta = models.TextField(blank=True)
    tag_en = models.TextField(blank=True)
    tag_ta = models.TextField(blank=True)
    rating = models.SmallIntegerField(default=5)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "reviews"
        ordering = ["sort_order", "id"]


class BridalPackage(ReadOnlyModel):
    slug = models.SlugField(unique=True)
    tag_en = models.TextField(blank=True)
    tag_ta = models.TextField(blank=True)
    title_en = models.TextField()
    title_ta = models.TextField(blank=True)
    desc_en = models.TextField(blank=True)
    desc_ta = models.TextField(blank=True)
    points_en = models.TextField(blank=True)     # one point per line
    points_ta = models.TextField(blank=True)
    wa_en = models.TextField(blank=True)         # WhatsApp message (plain text)
    wa_ta = models.TextField(blank=True)
    icon = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "bridal_packages"
        ordering = ["sort_order", "id"]
