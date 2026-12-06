"""Product catalog cards, filters and shared buyer FAQ rendering."""

from __future__ import annotations

from site_template_render import e, photo, render_template


def _view(catalog=None):
    if catalog is not None:
        return catalog
    from catalog_repository import compatibility_catalog
    return compatibility_catalog()


def category_card(cat, catalog=None):
    view = _view(catalog)
    name, slug, image, description = cat
    category = next((key for key, value in view.CAT.items() if value[1] == slug), None)
    if category:
        product = next(
            (item for item in view.SERIES.values()
             if item.get("category") == category and item.get("manualNew") and item.get("images")),
            None,
        )
        if product:
            image = product["images"][0]
    return render_template(
        "category-card",
        URL="/collections/" + e(slug) + "/",
        IMAGE=photo(image, name),
        TITLE=e(name),
    )


def public_display_name(item):
    # The source lists model 2506 as 60ml; this is unverified and must not be
    # repeated as a factual capacity claim in the public catalog label.
    if str(item.get("model")) == "2506":
        return "Plastic Sports Water Bottle — Model 2506"
    return str(item["name"]).replace("透明款", " (Transparent Variant)")


def model_label(value):
    return str(value).replace("透明款", " (Transparent Variant)")


def product_card(item, catalog=None):
    view = _view(catalog)
    image = item["images"][0]
    two_way = item.get("category") == "Two-Way Drinking Cups"
    if two_way:
        from factory_catalog_locales import _card_title
        title = _card_title(item, "en")
    else:
        title = public_display_name(item)
    model = model_label(item["model"])
    from scripts.catalog_capacity import catalog_volume_numbers, volume_terms
    from scripts.catalog_source_facts import verified_source_material
    numbers = catalog_volume_numbers(item)
    capacity = volume_terms(numbers, "en") if numbers else ""
    material = verified_source_material(item)
    procurement = "wholesale B2B OEM factory manufacturer custom plastic material options"
    searchable = (title + " " + model + " " + str(item.get("capacity", "")) + " "
                  + capacity + " " + material + " " + procurement).lower()
    capacity_html = '<span class="product-card__capacity">' + e(capacity) + '</span>' if capacity and not two_way else ""
    markers = ""
    if item.get("loNew") is True:
        markers += ' data-lo-reference="true"'
    if item.get("galleryReference") is True:
        markers += ' data-gallery-reference="true"'
    return render_template(
        "product-card",
        CATEGORY=e(view.CAT[item["category"]][1]),
        SEARCH=e(searchable),
        URL="/products/" + e(item["slug"]) + "/",
        IMAGE=photo(image, title + " model " + model),
        MODEL=e(model),
        TITLE=e(title),
        CAPACITY=capacity_html,
        MARKERS=markers,
    )


def product_grid(items, catalog=None):
    view = _view(catalog)
    return '<div class="grid grid--4 product-grid">' + "".join(product_card(item, view) for item in items) + "</div>"


def filters(with_categories=True, catalog=None):
    view = _view(catalog)
    options = '<option value="">All product categories</option>' + "".join(
        '<option value="' + x[1] + '">' + e(x[0]) + '</option>' for x in view.CAT.values()
    )
    category = '<select aria-label="Filter category" data-catalog-category>' + options + '</select>' if with_categories else ""
    return render_template("catalog-filter", CATEGORY_FILTER=category)


def pagination(count=None):
    if count is not None:
        from catalog_crawlable_pagination import navigation
        return navigation(count)
    return render_template("catalog-pagination")


FAQS = [
    ("Can you customize bottle colors and logos?", "We can review logo artwork, colors and packaging for each selected model. Available decoration methods and order requirements are confirmed during quotation."),
    ("What is your MOQ for wholesale orders?", "Minimum order quantity depends on bottle model, stock availability and customization. Send us the products and estimated volume to get an accurate answer."),
    ("Do you offer samples before bulk production?", "Sample availability, lead time and cost are confirmed according to the product and destination. Please include your model number and required custom work."),
    ("Which bottle materials can you supply?", "PC, Tritan, PP and PETG options are available according to customer requirements. Ask about BPA-free options for a selected model and request documentation for your destination market."),
    ("Do you have your own factory?", "XUYI operates its own manufacturing facility and may coordinate production through selected partner facilities for some products. We confirm project requirements and applicable quality controls."),
    ("How long does production and shipping take?", "Production and shipping timelines depend on model, order quantity, materials, custom artwork and destination. We provide an order-specific timeline after reviewing requirements."),
    ("Can I send a product drawing or a similar product sample?", "Yes, you can describe the target design and send artwork or specifications. Our team can evaluate what can be supplied or customized and whether tooling is needed."),
    ("Can we mix colors or different models in one order?", "Possible combinations depend on the bottle series, packing process and order quantity. Include your requested color and model breakdown when asking for a quote."),
    ("Can you provide test reports for my export market?", "Please specify the model, destination country and required standards. Any documents offered must match the actual product, material and valid test scope."),
    ("Are there online prices or a shopping cart?", "No. This is a business-to-business quotation website. We quote based on model, quantity, customization and delivery terms."),
]


def faq_html(items=None):
    rows = "".join("<details><summary>" + e(question) + "</summary><p>" + e(answer) + "</p></details>"
                   for question, answer in (items or FAQS))
    return render_template("faq-list", CONTENT=rows)



