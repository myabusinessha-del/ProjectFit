from copy import deepcopy
from math import ceil, isfinite
CATALOG = [
    {'id':'oats','name':'Oats','unit_g':1000,'price':45,'kcal':389,'protein':16.9,'carbs':66.3,'fat':6.9,'fibre':10.6,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'eggs','name':'Eggs','unit_g':24*50,'price':70,'kcal':143,'protein':12.6,'carbs':0.7,'fat':9.5,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'chicken','name':'Chicken breast','unit_g':1500,'price':150,'kcal':120,'protein':22.5,'carbs':0,'fat':2.6,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'mince','name':'Lean beef mince','unit_g':500,'price':90,'kcal':176,'protein':26,'carbs':0,'fat':8,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'tuna','name':'Tuna','unit_g':170,'price':18,'kcal':116,'protein':26,'carbs':0,'fat':0.8,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'rice','name':'Rice','unit_g':2000,'price':45,'kcal':360,'protein':7.1,'carbs':79.3,'fat':0.7,'fibre':1.3,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'potato','name':'Potatoes','unit_g':2500,'price':45,'kcal':77,'protein':2,'carbs':17.5,'fat':0.1,'fibre':2.2,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'frozenveg','name':'Frozen mixed vegetables','unit_g':1000,'price':40,'kcal':60,'protein':3,'carbs':10,'fat':0.5,'fibre':3.5,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'banana','name':'Bananas','unit_g':1000,'price':30,'kcal':89,'protein':1.1,'carbs':22.8,'fat':0.3,'fibre':2.6,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'peanut','name':'Peanut butter','unit_g':800,'price':55,'kcal':588,'protein':25,'carbs':20,'fat':50,'fibre':6,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'milk','name':'Low-fat milk','unit_g':2000,'price':40,'kcal':46,'protein':3.4,'carbs':4.8,'fat':1.5,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'whey','name':'Whey protein','unit_g':1000,'price':450,'kcal':400,'protein':75,'carbs':10,'fat':7,'fibre':0,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'soymilk','name':'Soy milk','unit_g':1000,'price':25,'kcal':33,'protein':3.3,'carbs':0.7,'fat':1.8,'fibre':0.6,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'tofu','name':'Firm tofu','unit_g':500,'price':55,'kcal':144,'protein':15.7,'carbs':3.5,'fat':8.7,'fibre':1.2,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'lentils','name':'Dry lentils','unit_g':500,'price':35,'kcal':352,'protein':24.6,'carbs':63.1,'fat':1.1,'fibre':10.7,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'chickpeas','name':'Dry chickpeas','unit_g':500,'price':32,'kcal':364,'protein':19.3,'carbs':60.7,'fat':6,'fibre':17.4,'stores':['Checkers','Pick n Pay','Woolworths']},
    {'id':'pea_protein','name':'Pea protein','unit_g':1000,'price':320,'kcal':380,'protein':80,'carbs':5,'fat':6,'fibre':2,'stores':['Checkers','Pick n Pay','Woolworths']},
]

# These are catalogue-level ingredient groups, not a guarantee against traces,
# undeclared ingredients or supplier cross-contact.
ALLERGEN_INGREDIENTS = {
    'peanut': {'peanut'},
    'milk': {'milk', 'whey'},
    'egg': {'eggs'},
    'soy': {'soymilk', 'tofu'},
    'fish': {'tuna'},
}
CATALOG_BY_ID = {item['id']: item for item in CATALOG}
CATALOG_BY_NAME = {item['name']: item for item in CATALOG}

MEALS = [
    ('Breakfast','Protein oats', [('oats',70),('milk',250),('banana',100),('peanut',10)]),
    ('Breakfast','Egg oats', [('eggs',150),('oats',50),('banana',100)]),
    ('Lunch','Chicken rice bowl', [('chicken',180),('rice',100),('frozenveg',200)]),
    ('Lunch','Tuna rice bowl', [('tuna',170),('rice',100),('frozenveg',200)]),
    ('Dinner','Chicken potato bowl', [('chicken',180),('potato',300),('frozenveg',200)]),
    ('Dinner','Mince potato bowl', [('mince',180),('potato',300),('frozenveg',200)]),
    ('Snack','Whey banana shake', [('whey',35),('banana',100),('milk',200)]),
    ('Snack','Egg peanut snack', [('eggs',100),('peanut',15),('banana',100)]),
]
VEGETARIAN_MEALS = {
    'lunch': ('Lunch', 'Egg rice bowl', [('eggs',150),('rice',100),('frozenveg',200)]),
    'dinner': ('Dinner', 'Egg and potato bowl', [('eggs',150),('potato',300),('frozenveg',200)]),
}
VEGAN_MEALS = {
    'breakfast': ('Breakfast', 'Vegan protein oats', [('oats',70),('soymilk',250),('banana',100),('peanut',10)]),
    'lunch': ('Lunch', 'Lentil rice bowl', [('lentils',70),('rice',80),('frozenveg',200)]),
    'dinner': ('Dinner', 'Tofu potato bowl', [('tofu',150),('potato',300),('frozenveg',200)]),
    'snack': ('Snack', 'Soy banana smoothie', [('soymilk',200),('banana',100),('peanut',15)]),
}


def _validated_number(value, label, minimum=None, strict_minimum=False):
    if isinstance(value, bool):
        raise ValueError(f'{label} must be a valid number.')
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f'{label} must be a valid number.')
    if not isfinite(number):
        raise ValueError(f'{label} must be a finite number.')
    if minimum is not None:
        invalid = number <= minimum if strict_minimum else number < minimum
        if invalid:
            qualifier = 'greater than' if strict_minimum else 'at least'
            raise ValueError(f'{label} must be {qualifier} {minimum}.')
    return number


def validate_catalogue(catalogue=None):
    """Validate catalogue data before it can affect nutrition or shopping totals."""
    entries = CATALOG if catalogue is None else catalogue
    if not isinstance(entries, (list, tuple)) or not entries:
        raise ValueError('Food catalogue must be a non-empty list.')

    seen_ids = set()
    seen_names = set()
    numeric_fields = (
        ('unit_g', 'pack size', True),
        ('price', 'pack price', False),
        ('kcal', 'calories per 100 g', False),
        ('protein', 'protein per 100 g', False),
        ('carbs', 'carbohydrates per 100 g', False),
        ('fat', 'fat per 100 g', False),
        ('fibre', 'fibre per 100 g', False),
    )

    for index, item in enumerate(entries, start=1):
        label = f'Catalogue item {index}'
        if not isinstance(item, dict):
            raise ValueError(f'{label} must be an object.')

        for field, description, seen in (
            ('id', 'identifier', seen_ids),
            ('name', 'name', seen_names),
        ):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f'{label} {description} is required.')
            normalized = value.strip().casefold()
            if normalized in seen:
                raise ValueError(f'{label} has a duplicate {description}.')
            seen.add(normalized)

        for field, description, strict_minimum in numeric_fields:
            number = _validated_number(
                item.get(field),
                f'{label} {description}',
                0,
                strict_minimum=strict_minimum,
            )
            if field == 'unit_g' and not number.is_integer():
                raise ValueError(f'{label} pack size must be a whole number of grams.')

        stores = item.get('stores', [])
        if not isinstance(stores, list) or any(
            not isinstance(store, str) or not store.strip()
            for store in stores
        ):
            raise ValueError(f'{label} stores must be a list of retailer names.')
        normalized_stores = [store.strip().casefold() for store in stores]
        if len(normalized_stores) != len(set(normalized_stores)):
            raise ValueError(f'{label} contains duplicate retailer names.')

    return True


# Fail fast if a future catalogue edit contains ambiguous or unsafe pricing data.
validate_catalogue()


def _validated_days(value):
    if isinstance(value, bool):
        raise ValueError('Days must be a whole number between 1 and 14.')
    try:
        days_number = float(value)
    except (TypeError, ValueError):
        raise ValueError('Days must be a whole number between 1 and 14.')
    if not isfinite(days_number) or not days_number.is_integer():
        raise ValueError('Days must be a whole number between 1 and 14.')
    days = int(days_number)
    if days < 1 or days > 14:
        raise ValueError('Days must be between 1 and 14.')
    return days


def _validated_meals_per_day(value):
    """Accept only the three meal counts exposed by the planner UI."""
    message = 'Meals per day must be 3, 4 or 5.'
    if isinstance(value, bool):
        raise ValueError(message)
    try:
        count = float(value)
    except (TypeError, ValueError):
        raise ValueError(message)
    if not isfinite(count) or not count.is_integer() or int(count) not in (3, 4, 5):
        raise ValueError(message)
    return int(count)


def validate_plan_request_payload(payload):
    """Validate raw API values before the service layer coerces them."""
    for field, label in (
        ('calories', 'Calorie target'),
        ('protein', 'Protein target'),
        ('budget', 'Budget'),
    ):
        if isinstance(payload.get(field), bool):
            raise ValueError(f'{label} must be a valid number.')

    if 'days' in payload and payload['days'] not in (None, ''):
        _validated_days(payload['days'])
    if 'meals_per_day' in payload and payload['meals_per_day'] not in (None, ''):
        _validated_meals_per_day(payload['meals_per_day'])
    for field, label in (
        ('vegetarian', 'Vegetarian selection'),
        ('vegan', 'Vegan selection'),
        ('use_whey', 'Protein powder selection'),
        ('optimize_budget', 'Budget optimisation selection'),
    ):
        if field in payload and not isinstance(payload[field], bool):
            raise ValueError(f'{label} must be true or false.')


    if 'excluded_allergens' in payload:
        selected = payload['excluded_allergens']
        if not isinstance(selected, list) or any(
            not isinstance(value, str) or value not in ALLERGEN_INGREDIENTS
            for value in selected
        ):
            raise ValueError(
                'Ingredient exclusions must be a list containing only: peanut, milk, egg, soy or fish.'
            )

    if 'macro_targets' in payload:
        macro_targets = payload['macro_targets']
        allowed_macro_targets = {'carbs', 'fat', 'fibre'}
        if not isinstance(macro_targets, dict) or any(
            key not in allowed_macro_targets for key in macro_targets
        ):
            raise ValueError(
                'Additional nutrition targets must contain only carbs, fat or fibre.'
            )
        for key, value in macro_targets.items():
            _validated_number(value, f'{key.title()} target', 0)


def apply_additional_macro_targets(plan, macro_targets):
    """Attach optional calculated carbohydrate, fat and fibre targets to a plan."""
    if not isinstance(plan, dict) or not isinstance(plan.get('daily_totals'), dict):
        raise ValueError('A generated meal plan with daily totals is required.')
    if not isinstance(macro_targets, dict) or any(
        key not in ('carbs', 'fat', 'fibre') for key in macro_targets
    ):
        raise ValueError('Additional nutrition targets must contain only carbs, fat or fibre.')
    if not macro_targets:
        return deepcopy(plan)

    result = deepcopy(plan)
    targets = result.get('targets')
    if not isinstance(targets, dict):
        targets = {}
    comparison = result.get('target_comparison')
    if not isinstance(comparison, dict):
        comparison = {}

    for key, value in macro_targets.items():
        target = _validated_number(value, f'{key.title()} target', 0)
        actual = _validated_number(
            result['daily_totals'].get(key), f'Daily {key}', 0
        )
        targets[key] = target
        comparison[key] = {
            'target': round(target, 1),
            'actual': round(actual, 1),
            'difference': round(actual - target, 1),
        }

    result['targets'] = targets
    result['target_comparison'] = comparison
    return result


def validate_macro_target_payload(payload):
    """Validate optional demographic numbers before service-layer conversion."""
    for field, label in (
        ('age', 'Age'),
        ('height_cm', 'Height'),
        ('weight_kg', 'Weight'),
    ):
        if field in payload and payload[field] not in (None, ''):
            _validated_number(payload[field], label, 0, strict_minimum=True)


def calc_food(items):
    out={k:0.0 for k in ('calories','protein','carbs','fat','fibre')}
    for item,g in items:
        c=next(x for x in CATALOG if x['id']==item); f=g/100
        out['calories']+=c['kcal']*f; out['protein']+=c['protein']*f; out['carbs']+=c['carbs']*f; out['fat']+=c['fat']*f; out['fibre']+=c['fibre']*f
    return out


def cost_for(items):
    total=0
    for item,g in items:
        c=next(x for x in CATALOG if x['id']==item); total += g/c['unit_g']*c['price']
    return total


def build_shopping_item(catalogue_item, required_grams):
    """Build a validated pack-cost line with price provenance and surplus."""
    validate_catalogue([catalogue_item])
    required_grams = _validated_number(required_grams, 'Required food quantity', 0)
    pack_size = int(_validated_number(
        catalogue_item['unit_g'], 'Pack size', 0, strict_minimum=True
    ))
    pack_price = _validated_number(catalogue_item['price'], 'Pack price', 0)
    pack_price = int(pack_price) if pack_price.is_integer() else pack_price

    packs = ceil(required_grams / pack_size)
    required_display_grams = round(required_grams)
    purchased_grams = packs * pack_size
    surplus_grams = max(0, purchased_grams - required_display_grams)
    return {
        'food': catalogue_item['name'],
        'required_g': required_display_grams,
        'pack_g': pack_size,
        'packs': packs,
        'purchased_g': purchased_grams,
        'surplus_g': surplus_grams,
        'price_per_pack': pack_price,
        'estimated_cost': round(packs * pack_price, 2),
        'estimated_price_per_100g': round(pack_price / pack_size * 100, 2),
        'price_status': 'planning_estimate',
        'price_source': 'static_catalogue',
        'price_verified': False,
        'retailer_prices_verified': False,
        'price_checked_at': None,
        'stores': list(catalogue_item.get('stores', [])),
    }


def add_scaled(target, meals):
    return [{'meal':meal_name,'name':meal_name,'items':list(meal_items)} for meal_name,meal_items in meals]


def calculate_targets(age,height_cm,weight_kg,sex,activity,goal):
    age = _validated_number(age, 'Age', 0, strict_minimum=True)
    height_cm = _validated_number(height_cm, 'Height', 0, strict_minimum=True)
    weight_kg = _validated_number(weight_kg, 'Weight', 0, strict_minimum=True)

    sex_key = str(sex or '').strip().lower()
    if sex_key in ('male', 'm'):
        s = 5
    elif sex_key in ('female', 'f'):
        s = -161
    else:
        raise ValueError('Sex must be Male or Female for this calculation.')

    factors={'sedentary':1.2,'light':1.375,'moderate':1.55,'high':1.725,'very_high':1.9}
    activity_key = str(activity or '').strip().lower()
    if activity_key not in factors:
        raise ValueError('Activity must be one of: sedentary, light, moderate, high, very_high.')

    adj={'lose':0.80,'recomp':0.90,'maintain':1.0,'gain':1.10}
    goal_key = str(goal or '').strip().lower()
    if goal_key not in adj:
        raise ValueError('Goal must be one of: lose, recomp, maintain, gain.')

    bmr=10*weight_kg+6.25*height_cm-5*age+s
    tdee=bmr*factors[activity_key]; calories=round(tdee*adj[goal_key]/50)*50
    protein=round(max(1.6,2.0 if goal_key in ('lose','recomp') else 1.6)*weight_kg/5)*5
    fat=round(max(0.7*weight_kg, calories*0.25/9)/5)*5
    carbs=max(0,round((calories-protein*4-fat*9)/4/5)*5)
    return {'bmr':round(bmr),'tdee':round(tdee),'calories':calories,'protein':protein,'carbs':carbs,'fat':fat,'fibre':30,'method':'Mifflin-St Jeor + activity/goal adjustment; planning estimate'}


def plan_for(calories, protein, budget, meals_per_day=4, days=7, vegetarian=False, use_whey=True, vegan=False):
    calories = _validated_number(calories, 'Calorie target', 0, strict_minimum=True)
    protein = _validated_number(protein, 'Protein target', 0)

    days = _validated_days(days)

    if isinstance(budget, bool):
        raise ValueError('Budget must be a non-negative number.')
    try:
        budget = float(budget)
    except (TypeError, ValueError):
        raise ValueError('Budget must be a non-negative number.')
    if not isfinite(budget) or budget < 0:
        raise ValueError('Budget must be a non-negative number.')

    choices={'breakfast':MEALS[0] if use_whey else MEALS[1],'lunch':MEALS[2],'dinner':MEALS[4],'snack':MEALS[6] if use_whey else MEALS[7]}
    if vegan: choices.update(VEGAN_MEALS)
    elif vegetarian: choices.update(VEGETARIAN_MEALS)
    try:
        meal_count_number = float(meals_per_day)
        if (
            isinstance(meals_per_day, bool)
            or not isfinite(meal_count_number)
            or not meal_count_number.is_integer()
            or int(meal_count_number) not in (3, 4, 5)
        ):
            meals_per_day = 4
        else:
            meals_per_day = int(meal_count_number)
    except (TypeError, ValueError):
        meals_per_day = 4

    def meal_entry(key):
        meal, name, items = choices[key]
        return {'meal': meal, 'name': name, 'items': list(items)}

    breakfast = meal_entry('breakfast')
    lunch = meal_entry('lunch')
    snack = meal_entry('snack')
    dinner = meal_entry('dinner')

    if meals_per_day == 3:
        breakfast['name'] += ' + snack'
        breakfast['items'].extend(snack['items'])
        base = [breakfast, lunch, dinner]
    elif meals_per_day == 5:
        if vegan and use_whey:
            snack_one = {'meal': 'Snack', 'name': 'Pea protein shake', 'items': [('pea_protein', 30), ('soymilk', 200)]}
        elif vegan:
            snack_one = {'meal': 'Snack', 'name': 'Roasted chickpea snack', 'items': [('chickpeas', 40)]}
        elif use_whey:
            snack_one = {'meal': 'Snack', 'name': 'Whey shake', 'items': [('whey', 35), ('milk', 200)]}
        else:
            snack_one = {'meal': 'Snack', 'name': 'Egg and peanut snack', 'items': [('eggs', 100), ('peanut', 15)]}
        snack_two = {'meal': 'Snack', 'name': 'Banana snack', 'items': [('banana', 100)]}
        base = [breakfast, lunch, snack_one, snack_two, dinner]
    else:
        base = [breakfast, lunch, snack, dinner]

    protein_adjustment_meal = base[0] if meals_per_day == 3 else base[2]
    macros=calc_food([(i,g) for m in base for i,g in m['items']])
    if macros['protein'] < protein:
        if vegan:
            protein_food, protein_per_gram, adjustment_meal = 'tofu', 0.157, base[-1]
        elif vegetarian:
            protein_food, protein_per_gram, adjustment_meal = 'eggs', 0.126, base[-1]
        else:
            protein_food, protein_per_gram, adjustment_meal = 'chicken', 0.225, base[1]
        extra=max(0,(protein-macros['protein'])/protein_per_gram)
        adjustment_meal['items'].append((protein_food,min(150,extra)))
        macros=calc_food([(i,g) for m in base for i,g in m['items']])
    if macros['protein'] < protein and use_whey:
        powder = 'pea_protein' if vegan else 'whey'
        protein_per_gram = 0.8 if vegan else 0.75
        maximum_grams = 60 if vegan else 35
        extra=max(0,(protein-macros['protein'])/protein_per_gram)
        protein_adjustment_meal['items'].append((powder,min(maximum_grams,extra)))
        macros=calc_food([(i,g) for m in base for i,g in m['items']])
    remaining=max(0,calories-macros['calories'])
    if remaining:
        base[1]['items'].append(('rice',min(180,remaining/3.6))); macros=calc_food([(i,g) for m in base for i,g in m['items']]); remaining=max(0,calories-macros['calories'])
        if remaining: base[-1]['items'].append(('potato',min(250,remaining/0.77)))
    macros=calc_food([(i,g) for m in base for i,g in m['items']]); fat_gap=max(0,70-macros['fat'])
    if fat_gap:
        pb=min(50,fat_gap/0.5); base[0]['items'].append(('peanut',pb)); added=pb*5.88
        for idx,(food,g) in enumerate(base[1]['items']):
            if food=='rice': base[1]['items'][idx]=(food,max(0,g-added/3.6)); break
    daily=[]
    for m in base:
        fm=calc_food(m['items']); daily.append({'meal':m['meal'],'name':m['name'],'items':[{'food':next(c['name'] for c in CATALOG if c['id']==i),'grams':round(g,0)} for i,g in m['items']],**fm})
    daily_tot={k:sum(m[k] for m in daily) for k in ('calories','protein','carbs','fat','fibre')}
    weekly={}
    for m in daily:
        for x in m['items']: weekly[x['food']]=weekly.get(x['food'],0)+x['grams']*days
    shopping=[]
    for name,grams in weekly.items():
        c=next(c for c in CATALOG if c['name']==name)
        shopping.append(build_shopping_item(c, grams))
    total_cost=sum(x['estimated_cost'] for x in shopping)
    budget_for_plan = budget * days / 7
    target_comparison = {}
    for key, target in (('calories', calories), ('protein', protein)):
        actual = round(daily_tot[key], 1)
        target_value = round(target, 1)
        target_comparison[key] = {
            'target': target_value,
            'actual': actual,
            'difference': round(actual - target_value, 1),
        }

    return {
        'targets': {'calories': calories, 'protein': protein, 'budget': budget},
        'days': days,
        'meals_per_day': len(daily),
        'daily': daily,
        'daily_totals': daily_tot,
        'target_comparison': target_comparison,
        'shopping': shopping,
        'estimated_total': round(total_cost, 2),
        'budget': budget,
        'budget_for_plan': round(budget_for_plan, 2),
        'budget_status': 'WITHIN BUDGET' if total_cost <= budget_for_plan else 'OVER BUDGET',
        'catalogue_price_status': 'planning_estimate',
        'retailer_prices_verified': False,
        'catalogue_note': 'Weekly budget is prorated to the selected plan duration. Prices are static ProjectFit planning estimates, not retailer quotes. Retailer-specific prices, pack sizes and product availability have not been verified; listed stores are suggestions only. Check current prices and product labels before purchase.',
    }


def apply_ingredient_exclusions(plan, excluded_allergens):
    """Remove selected catalogue ingredients and rebuild nutrition and pack costs.

    This is an ingredient-list filter only. It cannot detect traces, undeclared
    ingredients, supplier formulation changes or cross-contact.
    """
    if not isinstance(plan, dict):
        raise ValueError('A generated meal plan is required.')
    if not isinstance(excluded_allergens, list):
        raise ValueError('Ingredient exclusions must be a list.')

    selected = []
    for allergen in excluded_allergens:
        if not isinstance(allergen, str) or allergen not in ALLERGEN_INGREDIENTS:
            raise ValueError(
                'Choose supported ingredient exclusions: peanut, milk, egg, soy or fish.'
            )
        if allergen not in selected:
            selected.append(allergen)

    result = deepcopy(plan)
    result['excluded_allergens'] = selected
    if not selected:
        return result

    daily = plan.get('daily')
    if not isinstance(daily, list) or not daily:
        raise ValueError('Daily meal details are unavailable.')

    excluded_ids = set()
    for allergen in selected:
        excluded_ids.update(ALLERGEN_INGREDIENTS[allergen])

    rebuilt = []
    removed = set()
    macro_keys = ('calories', 'protein', 'carbs', 'fat', 'fibre')

    for meal in daily:
        if not isinstance(meal, dict) or not isinstance(meal.get('items'), list):
            raise ValueError('A meal has an invalid ingredient list.')

        pairs = []
        displayed_items = []
        for item in meal['items']:
            if not isinstance(item, dict):
                raise ValueError('An ingredient entry is invalid.')
            catalogue_item = CATALOG_BY_NAME.get(item.get('food'))
            if catalogue_item is None:
                raise ValueError(
                    'Cannot apply ingredient exclusions to an item outside the current food catalogue.'
                )
            grams = _validated_number(
                item.get('grams'), f"{catalogue_item['name']} quantity", 0
            )
            if catalogue_item['id'] in excluded_ids:
                removed.add(catalogue_item['name'])
                continue
            pairs.append((catalogue_item['id'], grams))
            displayed_items.append({
                'food': catalogue_item['name'],
                'grams': round(grams, 0),
            })

        if not displayed_items:
            meal_name = meal.get('name') or 'meal'
            raise ValueError(
                f"Excluding the selected ingredients leaves '{meal_name}' with no ingredients. Choose fewer exclusions."
            )

        rebuilt.append({
            **meal,
            'items': displayed_items,
            **calc_food(pairs),
        })

    days = _validated_days(plan.get('days'))
    daily_totals = {
        key: sum(float(meal[key]) for meal in rebuilt)
        for key in macro_keys
    }

    required_by_id = {}
    for meal in rebuilt:
        for item in meal['items']:
            catalogue_item = CATALOG_BY_NAME[item['food']]
            required_by_id[catalogue_item['id']] = (
                required_by_id.get(catalogue_item['id'], 0)
                + float(item['grams']) * days
            )

    shopping = []
    for item_id, required_grams in required_by_id.items():
        if required_grams <= 0:
            continue
        catalogue_item = CATALOG_BY_ID[item_id]
        shopping.append(build_shopping_item(catalogue_item, required_grams))

    estimated_total = round(sum(item['estimated_cost'] for item in shopping), 2)
    budget_limit = plan.get('budget_for_plan')
    if budget_limit is None and plan.get('budget') is not None:
        budget_limit = _validated_number(plan['budget'], 'Budget', 0) * days / 7

    if budget_limit is not None:
        budget_limit = _validated_number(budget_limit, 'Plan budget', 0)
        result['budget_status'] = (
            'WITHIN BUDGET' if estimated_total <= budget_limit else 'OVER BUDGET'
        )
    else:
        result['budget_status'] = 'COMPARISON UNAVAILABLE'

    targets = plan.get('targets')
    target_comparison = {}
    if isinstance(targets, dict):
        for key in ('calories', 'protein'):
            if key not in targets:
                continue
            target = _validated_number(targets[key], f'{key.title()} target', 0)
            actual = round(daily_totals[key], 1)
            target_comparison[key] = {
                'target': round(target, 1),
                'actual': actual,
                'difference': round(actual - target, 1),
            }

    result.update({
        'daily': rebuilt,
        'daily_totals': daily_totals,
        'target_comparison': target_comparison,
        'shopping': shopping,
        'estimated_total': estimated_total,
        'days': days,
        'excluded_allergens': selected,
        'ingredient_exclusions': {
            'selected': selected,
            'removed': sorted(removed),
            'note': (
                'This filter removes listed catalogue ingredients only. Verify labels, '
                'traces and supplier cross-contact before use.'
            ),
        },
    })
    return result
