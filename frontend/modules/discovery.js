/* =========================================================
   PROGRAMME COMPARISON
========================================================= */

async function compare() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          PROGRAMME COMPARISON
        </div>


        <h1 class="title">
          Compare programmes.
        </h1>


        <p class="muted">
          Select programmes to compare their
          core academic information.
        </p>


        <div
          id="compareOptions"
          class="grid cards"
        >

          <div class="card">
            Loading programmes…
          </div>

        </div>


        <div
          id="compareResult"
          style="margin-top:24px"
        ></div>

      </div>

    </section>

  `);


  const options =
    document.getElementById(
      'compareOptions'
    );


  const result =
    document.getElementById(
      'compareResult'
    );


  if (!options || !result) {
    return;
  }


  try {

    const data =
      await api('/programmes');


    const list =
      Array.isArray(data)
        ? data
        : (
            Array.isArray(data?.items)
              ? data.items
              : (
                  Array.isArray(data?.data)
                    ? data.data
                    : []
                )
          );


    options.innerHTML = `

      <form
        id="compareForm"
        class="card form"
      >

        <h3>
          Select programmes
        </h3>


        ${
          list
            .map(
              p => `

                <label
                  style="display:block;margin:10px 0"
                >

                  <input
                    type="checkbox"
                    name="programme"
                    value="${esc(p?.id)}"
                  >

                  ${esc(
                    p?.name ||
                    `Programme ${p?.id}`
                  )}

                </label>

              `
            )
            .join('')
        }


        <button
          class="btn primary"
          type="submit"
        >
          Compare Selected
        </button>

      </form>

    `;


    const form =
      document.getElementById(
        'compareForm'
      );


    if (!form) {
      return;
    }


    form.onsubmit =
      event => {

        event.preventDefault();


        const selected =
          [
            ...form.querySelectorAll(
              'input[name="programme"]:checked'
            )
          ]
            .map(
              checkbox =>
                Number(
                  checkbox.value
                )
            );


        if (selected.length < 2) {

          result.innerHTML = `

            <div class="notice error">

              Select at least two programmes.

            </div>

          `;

          return;

        }


        const programmesSelected =
          list.filter(
            p =>
              selected.includes(
                Number(p?.id)
              )
          );


        result.innerHTML = `

          <div class="card">

            <h2>
              Comparison
            </h2>


            <div class="table-wrap">

              <table>

                <thead>

                  <tr>

                    <th>
                      Attribute
                    </th>

                    ${
                      programmesSelected
                        .map(
                          p => `

                            <th>
                              ${esc(
                                p?.name
                              )}
                            </th>

                          `
                        )
                        .join('')
                    }

                  </tr>

                </thead>


                <tbody>


                  <tr>

                    <th>
                      Degree
                    </th>

                    ${
                      programmesSelected
                        .map(
                          p => `

                            <td>
                              ${esc(
                                p?.degree ||
                                '—'
                              )}
                            </td>

                          `
                        )
                        .join('')
                    }

                  </tr>


                  <tr>

                    <th>
                      Duration
                    </th>

                    ${
                      programmesSelected
                        .map(
                          p => `

                            <td>
                              ${esc(
                                p?.duration_years ??
                                '—'
                              )}
                              years
                            </td>

                          `
                        )
                        .join('')
                    }

                  </tr>


                  <tr>

                    <th>
                      Annual Fee
                    </th>

                    ${
                      programmesSelected
                        .map(
                          p => `

                            <td>
                              ₹${formatINR(
                                p?.fee_yearly
                              )}
                            </td>

                          `
                        )
                        .join('')
                    }

                  </tr>


                  <tr>

                    <th>
                      Minimum %
                    </th>

                    ${
                      programmesSelected
                        .map(
                          p => `

                            <td>
                              ${esc(
                                p?.min_percentage ??
                                '—'
                              )}%
                            </td>

                          `
                        )
                        .join('')
                    }

                  </tr>


                </tbody>

              </table>

            </div>

          </div>

        `;

      };


  } catch (error) {

    options.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load programmes.'
        )}

      </div>

    `;

  }

}


/* =========================================================
   KNOWLEDGE SEARCH
========================================================= */

async function knowledge() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          UNIVERSITY KNOWLEDGE
        </div>


        <h1 class="title">
          Search Arya University information.
        </h1>


        <form
          id="knowledgeForm"
          class="form card"
        >

          <label for="knowledgeQuery">
            Search
          </label>


          <input
            id="knowledgeQuery"
            placeholder="Search admissions, programmes, scholarships..."
            required
          >


          <button
            class="btn primary"
            type="submit"
          >
            Search
          </button>

        </form>


        <div
          id="knowledgeResults"
          style="margin-top:24px"
        ></div>

      </div>

    </section>

  `);


  const form =
    document.getElementById(
      'knowledgeForm'
    );


  const input =
    document.getElementById(
      'knowledgeQuery'
    );


  const results =
    document.getElementById(
      'knowledgeResults'
    );


  if (
    !form ||
    !input ||
    !results
  ) {
    return;
  }


  form.onsubmit =
    async event => {

      event.preventDefault();


      results.innerHTML =
        '<div class="card">Searching…</div>';


      try {

        const query =
          input.value.trim();


        const response =
          await api(
            '/knowledge/search?q=' +
            encodeURIComponent(query)
          );


        const items =
          Array.isArray(response)
            ? response
            : (
                Array.isArray(response?.items)
                  ? response.items
                  : (
                      Array.isArray(response?.results)
                        ? response.results
                        : []
                    )
              );


        results.innerHTML =
          items.length

            ? items
                .map(
                  item => `

                    <article class="card">

                      <h3>
                        ${esc(
                          item?.title ||
                          item?.name ||
                          'Result'
                        )}
                      </h3>

                      <p>
                        ${esc(
                          item?.content ||
                          item?.text ||
                          item?.description ||
                          ''
                        )}
                      </p>

                    </article>

                  `
                )
                .join('')

            : `

                <div class="card">

                  No matching information found.

                </div>

              `;


      } catch (error) {

        results.innerHTML = `

          <div class="card error">

            ${esc(
              error?.message ||
              'Knowledge search failed.'
            )}

          </div>

        `;

      }

    };

}


