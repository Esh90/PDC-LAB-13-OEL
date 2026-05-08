from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)
SOLR_URL = "http://localhost:8983/solr/ecommerce"

def flat(val, default=''):
    """Solr returns multi-valued fields as lists. Always give back a plain string."""
    if isinstance(val, list):
        return val[0] if val else default
    return val if val is not None else default

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query     = request.args.get('q', '').strip()
    category  = request.args.get('category', '').strip()
    brand     = request.args.get('brand', '').strip()
    min_price = request.args.get('min_price', '').strip()
    max_price = request.args.get('max_price', '').strip()
    sort      = request.args.get('sort', 'score desc')
    page      = int(request.args.get('page', 1))
    rows      = 12
    start     = (page - 1) * rows

    params = {
        'wt'             : 'json',
        'rows'           : rows,
        'start'          : start,
        'facet'          : 'true',
        'facet.field'    : ['category', 'brand'],
        'facet.mincount' : 1,
        'facet.limit'    : 20,
        'hl'             : 'true',
        'hl.fl'          : 'title,description',
        'hl.simple.pre'  : '<mark>',
        'hl.simple.post' : '</mark>',
        'hl.snippets'    : 2,
        'hl.fragsize'    : 150,
        'sort'           : sort,
        'fl'             : 'id,title,category,brand,price,rating,stock,description,tags,score',
    }

    if query:
        params['q']       = query
        params['defType'] = 'edismax'
        params['qf']      = 'title^5 brand^4 category^3 tags^2 description^1'
        params['mm']      = '1'
        params['pf']      = 'title^10'
    else:
        params['q'] = '*:*'

    fq = []
    if category:
        fq.append(f'category:"{category}"')
    if brand:
        fq.append(f'brand:"{brand}"')
    if min_price and max_price:
        fq.append(f'price:[{min_price} TO {max_price}]')
    elif min_price:
        fq.append(f'price:[{min_price} TO *]')
    elif max_price:
        fq.append(f'price:[* TO {max_price}]')
    if fq:
        params['fq'] = fq

    try:
        resp = requests.get(f'{SOLR_URL}/select', params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        docs         = data['response']['docs']
        num_found    = data['response']['numFound']
        highlighting = data.get('highlighting', {})
        facet_fields = data.get('facet_counts', {}).get('facet_fields', {})
        total_pages  = max(1, (num_found + rows - 1) // rows)

        def parse_facet(lst):
            return {lst[i]: lst[i+1] for i in range(0, len(lst)-1, 2)}

        clean_docs = []
        for doc in docs:
            hl        = highlighting.get(str(doc['id']), {})
            title_str = flat(doc.get('title', ''))
            desc_str  = flat(doc.get('description', ''))
            tags_str  = flat(doc.get('tags', ''))

            # Strip the " | " format tags came in as one string
            tags_clean = [t.strip() for t in tags_str.split('|') if t.strip()]

            clean_docs.append({
                'id'             : doc['id'],
                'title'          : title_str,
                'category'       : flat(doc.get('category', '')),
                'brand'          : flat(doc.get('brand', '')),
                'price'          : round(float(doc.get('price', 0)), 2),
                'rating'         : round(float(doc.get('rating', 0)), 1),
                'stock'          : int(doc.get('stock', 0)),
                'description'    : desc_str,
                'tags'           : tags_clean,
                'hl_title'       : hl.get('title',       [title_str])[0],
                'hl_description' : hl.get('description', [desc_str])[0],
            })

        return jsonify({
            'docs'        : clean_docs,
            'numFound'    : num_found,
            'totalPages'  : total_pages,
            'currentPage' : page,
            'query'       : query,
            'facets'      : {
                'category' : parse_facet(facet_fields.get('category', [])),
                'brand'    : parse_facet(facet_fields.get('brand', [])),
            },
        })

    except Exception as e:
        return jsonify({
            'error'      : str(e),
            'docs'       : [],
            'numFound'   : 0,
            'totalPages' : 1,
            'currentPage': page,
            'facets'     : {'category': {}, 'brand': {}},
            'query'      : query,
        }), 200


@app.route('/autocomplete')
def autocomplete():
    query = request.args.get('q', '').strip()
    if not query or len(query) < 2:
        return jsonify([])
    try:
        params = {
            'q'       : query,
            'defType' : 'edismax',
            'qf'      : 'title^3 brand^2',
            'wt'      : 'json',
            'rows'    : 8,
            'fl'      : 'title,brand,category',
        }
        resp   = requests.get(f'{SOLR_URL}/select', params=params, timeout=5)
        docs   = resp.json()['response']['docs']
        seen   = set()
        result = []
        for doc in docs:
            t = flat(doc.get('title', ''))
            if t and t not in seen:
                seen.add(t)
                result.append({
                    'title'    : t,
                    'brand'    : flat(doc.get('brand', '')),
                    'category' : flat(doc.get('category', '')),
                })
        return jsonify(result[:7])
    except Exception as e:
        return jsonify([])


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)