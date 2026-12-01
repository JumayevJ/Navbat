# NAVBAT Ideathon brief

## Problem, pilot, and evidence

A physical line asks visitors to trade usable time for certainty about their place. Staff can also struggle to communicate status consistently when a desk gets busy. Start with Uzbekistan campus service desks during enrollment or document collection, then extend to clinics’ reception desks and small service centers. Buyers are desk managers. Users are service staff and visitors.

**Pilot hypothesis.** A QR sign and a browser dashboard can reduce the time visitors spend standing near the desk while preserving a clear order. Interview staff and visitors at two desks. Observe one baseline shift and one comparable pilot shift per desk. Record join-to-service time, time physically near the desk, missed calls, support requests, and staff effort. Ask visitors whether they understood the QR and the estimated wait. Keep names and contact details out of the ticket dataset. The pilot should establish demand and operational impact before quoting a market figure.

| Competitor | Verified overlap | NAVBAT pilot opportunity |
| --- | --- | --- |
| Waitwhile | Virtual queues, QR and web entry, integrations. [Product page](https://waitwhile.com/solutions/queue-management-system/) | Test whether hands-on onboarding and a smaller first-day workflow fit campus desks. |
| Qminder | QR remote sign-in, visitor status pages and SMS options. [Remote sign-in documentation](https://help.qminder.com/how-does-remote-sign-in-work-in-qminder) | Test account-free, minimal-data tickets with Uzbek, Russian and English customer copy. |
| Qmatic | Virtual mobile tickets with link, SMS or QR entry. [Product sheet](https://www.qmatic.com/hubfs/Qmatic%20Mobile%20Ticket%20-%20Product%20Sheet.pdf) | Pilot on a laptop and phones the organization already owns. |

The proposed selling point is local onboarding, local-language visitor flows, and a QR sign that can open a queue using existing devices. Validate these advantages through head-to-head setup and usability tests.

## Business model canvas

| Element | Working hypothesis |
| --- | --- |
| Customer segments | Campus service centers first, then small clinics, municipal offices, and service businesses. |
| Value proposition | Visitors can wait wherever convenient and return when called. Staff get a visible, consistent order. |
| Channels | Direct campus outreach, referrals from pilot managers, and local implementation partners. |
| Customer relationships | Founder-led setup, on-site demo and self-service documentation. |
| Revenue | Free customer access. Free organization pilot tier. Test a monthly business plan for additional staff and locations, analytics and support, then enterprise integration contracts. |
| Key resources | Queue software, operational support, translation review and pilot partnerships. |
| Key activities | Installation, QR onboarding, uptime monitoring, feedback interviews and accessibility testing. |
| Key partners | Campus admins, local service organizations, accessibility advisers and future integration partners. |
| Cost structure | Hosting, support, onboarding, product maintenance and later optional message delivery. |

Start with two office managers who can approve a short pilot. Offer to place the signs and train staff in one shift. Ask both managers to evaluate a subscription offer after reviewing the pilot data. Expand through campus referrals and local service-sector groups if the pilot demonstrates repeat use.

## SWOT and roadmap

| Strengths | Weaknesses | Opportunities | Threats |
| --- | --- | --- | --- |
| Account-free tickets, no dedicated hardware, three customer languages. | Depends on phone access and connectivity. Wait estimates use a configurable average. | Peak campus periods and small service desks can support measurable pilots. | Existing vendors, inaccessible networks, and adoption friction at busy desks. |

1. Demonstrate reliable queue operation and collect feedback from two desks.
2. Add staff-assisted joins, organization-managed employees, operating hours and explicit data retention after observing real workflows.
3. Move state to PostgreSQL with row-level serialization and a shared rate limiter before horizontal scaling. Measure polling traffic first, then consider server-sent events and Web Push.
4. Add billing and branch controls when pilots show repeat use and willingness to pay.

Potential impact includes less time spent physically standing in line, more predictable access to services, and a clearer view of peak demand. Measure these outcomes in the pilot.

## Pitch deck sequence

1. A visitor’s experience standing in line.
2. NAVBAT’s QR-to-ticket workflow.
3. Live demo with one staff dashboard and two phones.
4. First customer and pilot measurement.
5. Verified alternatives and local positioning.
6. Business model and expansion.
7. Roadmap and ask for two pilot desks.

## Three-minute English pitch

A student has fifteen minutes before class. They need to collect a document, but at the service desk there is already a line. They can wait and risk being late, or come back and start again. The difficult part is uncertainty. They cannot tell when they will be served, and there is no easy way to leave the line without giving up their place.

NAVBAT gives that student a place in line from their phone. The organization puts a QR code at its entrance. The student scans it with the phone camera and receives a digital ticket. The ticket shows their position, the people ahead, and an estimated wait. When staff call their number, the ticket updates. They can read the visitor interface in Uzbek, Russian, or English.

Let’s see it. On this laptop I’m running the Student Help Desk. These two phones scan the same code. One gets ticket one and the other gets ticket two. I call the first visitor. That phone shows it is their turn, and the public display shows the same number. I complete that ticket. On the second phone the count drops to zero. I can call that visitor next. The phones used their ordinary browsers and neither visitor needed an account.

Products such as Waitwhile, Qminder, and Qmatic already validate the category. Our first question is whether we can make the experience easier to adopt in Uzbekistan’s small service desks. Local-language visitor screens, setup with existing phones and laptops, and hands-on onboarding are what we will test.

We’ll start with two campus desks, during a busy period when queue problems are easy to observe. We’ll measure time spent near the desk, missed calls, and staff effort against a comparable shift. Visitors will always join free. If the pilot shows staff value, we’ll test a monthly plan for organizations that need more staff, branches, or analytics.

Today we’re looking for two campus desks to run that pilot with us. With their feedback we can measure how much time can go back to visitors, improve the staff workflow, and decide where to expand. NAVBAT. Your time. Your life.

## Трёхминутный питч на русском

Представьте студента, у которого через пятнадцать минут начинается занятие. Нужно забрать документ, но у стойки уже очередь. Можно остаться и опоздать. Можно уйти и прийти позже, рискуя снова оказаться в конце. Самое сложное в этой ситуации — неопределённость. Студент не знает, когда его вызовут, и боится потерять своё место.

NAVBAT помогает занять место в очереди с телефона. Организация размещает QR-код у входа. Посетитель сканирует его обычной камерой и получает электронный талон. На экране видно, сколько людей впереди и сколько примерно ждать. Когда сотрудник вызывает талон, статус обновляется. Интерфейс для посетителей доступен на узбекском, русском и английском.

Посмотрим, как это работает. На ноутбуке открыта панель студенческого центра. Два телефона сканируют один QR-код. Первый получает талон номер один, второй — номер два. Я вызываю первого посетителя. На его телефоне появляется сообщение о вызове, а на общем экране — тот же номер. Я завершаю обслуживание. На втором телефоне теперь видно, что впереди никого нет. Можно вызвать следующего посетителя. В обоих случаях достаточно обычного браузера, и регистрация для посетителей не нужна.

На рынке уже есть Waitwhile, Qminder и Qmatic. Мы хотим проверить, насколько легко такую систему смогут внедрить небольшие сервисные точки в Узбекистане. Для этого мы предлагаем локализованный интерфейс, запуск на обычных телефонах и компьютерах и помощь при первой настройке.

Мы начнём с двух студенческих центров в период высокой нагрузки. Сравним сопоставимые смены и измерим, сколько времени люди проводят у стойки, сколько вызовов пропускают и сколько усилий требуется от сотрудников. Для посетителей очередь останется бесплатной. Если пилот покажет ценность для организаций, предложим проверить спрос на ежемесячный тариф с дополнительными сотрудниками, филиалами и аналитикой.

Сегодня мы ищем две площадки для такого пилота. Вместе с ними мы выясним, сколько времени можно вернуть посетителям, улучшим работу сотрудников и определим, где решение будет наиболее полезно. NAVBAT. Ваше время. Ваша жизнь.

## Judge questions

- **Why switch from a physical queue?** A visitor can step away while retaining their place. The pilot measures how often that happens and whether missed calls rise.
- **What if two people join at once?** Ticket numbers are assigned inside a serialized SQLite transaction. The database independently enforces uniqueness.
- **What if someone joins repeatedly?** The same browser receives the existing active ticket. Join requests are rate-limited. Separate browsers can still join, so higher-risk deployments may need staff-issued or rotating entry codes.
- **Do notifications work without the page?** Open ticket pages update automatically. Supported secure browsers can show system alerts with permission. Background push is a later feature.
- **How do you include visitors without a smartphone?** The pilot desk can continue serving them in person. Staff-assisted ticket creation is a roadmap item.
- **Will it scale?** The demo uses one persistent SQLite database. Before multi-location expansion, measure load, move to PostgreSQL and introduce shared delivery and rate-limit mechanisms as needed.
