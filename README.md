# cybersecuritybase.mooc.fi2026

## Link to the repository

LINK: https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026

## Instructions to run the project

1. Clone the repository with the command:

    ```bash
    git clone https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026.git
    ```

2. Navigate to root directory of the project (the directory which contains this README file).

    It is assumed that you have Python 3.12 or higher installed in your system. If not, please install it first.

3. Use the command `make setup` to create a virtual environment, install the dependencies in `requirements.txt`, and populate the database with sample data.

    *I don't know if running on Windows the `make` command will work, so if it doesn't work, just open the `Makefile` and run the commands in the `setup` target manually.*

4. Use the command `make run` to start the Django development server *(or activate the virtual environment and run `python3 manage.py runserver`)*.

## What is this project about?

It is a simple Django web application that allows users to create stories and rate them. The reviews should be annonymous, so that only the user that wrote the review can see the rate they gave to a story. The average rate of a story is shown to all logged-in users, but the individual rates are hidden.

All the functionalities described above are meant to be used only by logged-in users.

## Flaws

I used the [2021 OWASP Top 10 Web Application Security Risks](https://top10.owasp.org/2021/) as my reference.

**NOTE**: The screenshots of the fixing of an specific flaw are taken after only fixing that flaw, without fixing the other flaws (**only one flaw is fixed at a time**). This is to show that the fix of a specific flaw doesn't depend on the fix of another flaw.

---

### FLAW 1:&nbsp;&nbsp;`A03 Injection`

#### A. Exact source link pinpointing flaw 1

- [stories/views.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/views.py#L64-L79)

- [stories/templates/stories/reviews.html](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/templates/reviews.html#L25-L34)

#### B. Description of flaw 1

It's an **SQL injection** flaw.

When fetching the HTTP request `GET /stories/reviews/<username>` for listing all the reviews an user has written I didn't use Django's ORM to fetch the reviews.

Instead, I wrote manually a raw SQL query using user input directly with no sanitization.

**How to exploit it?** There are probably many different queries that can be injected, but the one I have found it's very dangerous because it allows to get all the users information (including their passwords or whether they are superusers or not).

```SQL
' AND '1'='0' UNION SELECT id, username, password, is_superuser FROM auth_user --
```

With a logged-in user, sending a `GET` request to the endpoint `/stories/reviews/'%20AND%20'1'%3D'0'%20UNION%20SELECT%20id,%20username,%20password,%20is_superuser%20FROM%20auth_user%20--/` will return all the users in the system, including their passwords (in plaintext) and whether they are superusers or not.

Here's a screenshot of the website after exploiting the SQL injection flaw:

![SQL Injection Flaw before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-before-1.png)

#### C. How to fix flaw 1

The fix for this flaw is to use Django's ORM instead of raw SQL queries. This can be done by replacing the raw SQL query with a Django query that uses the `username` parameter in a safe way.

<!-- Here are the two files that need to be modified in order to fix this flaw with the before and after screenshots of the code: -->

<!-- - [stories/views.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/views.py#L69)

    ![Views FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-before-1.png)

    ![Views FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-after-1.png)

- [stories/templates/stories/reviews.html](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/templates/reviews.html#L25)

    ![Reviews HTML FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-before-2.png)

    ![Reviews HTML FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-after-2.png) -->

Here's a screenshot of the same URL after fixing the SQL injection flaw, which now returns the list of reviews of the user `' AND '1'='0' UNION SELECT id, username, password, is_superuser FROM auth_user --` (a malicious username).

![SQL Injection Flaw after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-1-after-1.png)

---

### FLAW 2:&nbsp;&nbsp;`A01 Broken Access Control`

#### A. Exact source link pinpointing flaw 2

- [stories/views.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/views.py#L81-L84)

#### B. Description of flaw 2

Even after fixing the SQL injection flaw (see [flaw 1](#flaw-1a03-injection)), any logged-in user is still able to retrieve the reviews of any user in the system, when, as specified is the section [What is this project about?](#what-is-this-project-about), the reviews should be annonymous, so that only the user that created the review can see the rate they gave to a story.

**How to exploit it?** Any logged-in user can retrieve the reviews of any other user in the system by sending a `GET` request to the endpoint `/stories/reviews/<username>` with the username of the user whose reviews they want to retrieve.

Here we will supose that we are logged in as the user `user1` and we still be able to retrieve the reviews of the user `alice` by sending a `GET` request to the `/stories/reviews/alice` endpoint.

![Broken Access Control Flaw before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-2-before-1.png)

#### C. How to fix flaw 2

<!-- The easiest way to fix this flaw is to check if the user who is already logged in is the same user whose reviews are being requested. If they are not the same user, then the request will return a empty list of reviews.

Instead of raising a 403 Forbidden error, I decided to return an empty list of reviews, because if I did that, an attacker could use the 403 error to check if a user exists in the system or not. -->

The easiest way to fix this flaw is to check whether the logged-in user is the same user whose reviews are being requested. If they aren't the same user, the request returns an empty list of reviews.

Instead of raising a 403 Forbidden error, I returned an empty list of reviews because a 403 error would let an attacker check whether a user exists in the system.

<!-- Here's the code before and after the fix:

![Views FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-2-before-1.png)

![Views FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-2-after-1.png) -->

Here's the try of getting Alice's reviews after fixing the broken access control flaw, which now returns an empty list of reviews.

![Broken Access Control Flaw after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-2-after-1.png)

***A brief comment:** if we only fixed this flaw (and not the SQL injection one), a SQL injection would be more difficult to exploit, but still possible if an attacker creates a new user with a username the same as the injection query (see [flaw 1](#flaw-1-a03-injection)).*

---

### FLAW 3: A07 Identification and Authentication Failures

#### A. Exact source link pinpointing flaw 3

- [config/settings.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/config/settings.py#L87-L102)

#### B. Description of flaw 3

The system allows users to have weak passwords, which makes it easier for attackers to guess or brute-force them.

After populating the database with sample data, here is a screenshot of the admin panel showing the users's passwords, which can be as simple as `1234` or `admin`.

For populating the database with sample data, I used a custom management command which can be run as `python3 manage.py populate`.

![Identification and Authentication Failures Flaw before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-3-before-1.png)

#### C. How to fix flaw 3

In a default Django project, the system already has a password validation system that checks for weak passwords. However, in this project, I disabled it in order to make it easier to test the system.

So the fix for this flaw is to enable again the password validation system in Django by uncommenting the [lines 89-102](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/config/settings.py#L89-L102) in `settings.py`.
<!-- Here are the screenshots of the code before and after the fix:

![Settings FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-3-before-1.png)

![Settings FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-3-after-1.png) -->

Some of the password validators that Django provides are the password being too short, being too common (compared to a list of common passwords), being entirely numeric, or being too similar to the user's personal information.

Custom validators, such as, for example, checking if the password has at least one uppercase letter or one special character, can also be added to the system. But for this fix, I just enabled the default password validators that Django provides.

After fixing it, and running again the populate command (which cleans the database before populating it), here is a screenshot of the admin panel showing the users's passwords. As we can see, there are less users in the system because some of them had weak passwords and were not created in the database.

![Identification and Authentication Failures Flaw after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-3-after-1.png)

---

### FLAW 4: A02 Cryptographic Failures

#### A. Exact source link pinpointing flaw 4

- [PlaintextPasswordHasher (stories/hasher.py)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/hasher.py#L4-L25)

- [config/settings.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/conifg/settings.py#L136-L146)

- [stories/migrations/0002_migrate_plaintext_passwords.py.txt](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/migrations/0002_migrate_plaintext_passwords.py.txt)

#### B. Description of flaw 4

This flaw is caused because the system is storing the users's passwords in plaintext in the database.

This flaw is specially important when combined with an SQL injection flaw (see [flaw 1](#flaw-1a03-injection)), it allows an attacker to retrieve the password of any user in the system, including the admin user. If the passwords were hashed, the attacker would not be able to retrieve the password of any user in the system.

In that case, the attacker would only get the "method" to know if a password is correct or not, allowing brute-force attacks, without attacking the server directly; and if the password is strong enough, it would be very difficult for the attacker to guess it.

#### C. How to fix flaw 4

Django alredy provides a secure password hasher by default, so the fix is to comment out the [line 144](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/config/settings.py#L144) in `settings.py` and uncomment the [line 145](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/config/settings.py#L145). This can be seen in the following screenshots.

> [!NOTE]
>
> To make the fix correctly, we need an **aditional step**. We need to **migrate** the database after changing the password hasher.
>
> This is because if we don't do it, the users that have already been created in the database will still have their passwords stored in plaintext (still very vulnerables).
>
> But more important, that they won't be able to log in to the system because their passwords are stored in plaintext and the system is using a secure password hasher so they won't match.
>
> To do this, first you need to go to `/stories/migrations/0002_migrate_plaintext_passwords.py.txt` and remove the `.txt` extension from the file name. Then run the following command `python manage.py migrate stories` (with the server stopped).

Here is how the passwords are stored in the database before and after the fix:

![Cryptographic Failures Flaw before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-4-before-1.png)

![Cryptographic Failures Flaw after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-4-after-1.png)

---

### FLAW 5: CSRF (Cross-Site Request Forgery)

#### A. Exact source link pinpointing flaw 5

- [stories/views.py](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/views.py#L43-L49)

- [stories/templates/stories/index.html](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/blob/main/stories/templates/index.html#L60-L64)

#### B. Description of flaw 5

The system is vulnerable to CSRF attacks because the form that deletes a review uses the `GET` method instead of the `POST` method and it doesn't have CSRF protection.

**How to exploit it?** To tested, we can use the same approach mentioned in the exercise 18 (part 3) of the course.

```HTML
<html>
  <body>
    <img src="http://127.0.0.1:8000/stories/delete-review/?story_id=1" alt="">
  </body>
</html>
```

These are the same intructions that are given in that exercise (just a reminder if you don't want to go back to the course material):

```plaintext
"[...]

Instead, to test the file manually, do the following steps.

- Start the server.
- Login as admin.
- run python3 -m http.server 9000 (this will start a second web server).
- Go to http://127.0.0.1:9000/csrf.html (this will process the csrf message).
- Reload the original page where you have logged as admin.

[...]"
```

Here's is the flow of the CSRF attack:

  1. Alredy having logged in as the user `admin`, we can see the review for the story with id `1`.

  ![CSRF Flaw before fix (1/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-before-1.png)

  2. In the HTTP server running in port `9000`, we open the file `csrf.html` which contains the malicious code that will delete the review for the story with id `1`.

  ![CSRF Flaw before fix (2/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-before-2.png)

  3. Reload the original page where we are logged in as the user `admin` and we can see that the review for the story with id `1` has been deleted.

  ![CSRF Flaw before fix (3/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-before-3.png)

#### C. How to fix flaw 5

To fix this flaw, we need to change the method of the HTML form that deletes a review from `GET` to `POST` and add the CSRF protection token in the form.

<!-- ![Index HTML FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-before-1.png)

![Index HTML FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-after-1.png) -->

Also, we need to change the view that handles the deletion of a review to only accept `POST` requests.

<!-- ![Views FILE before fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-before-2.png)

![Views FILE after fix](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-after-2.png) -->

Here's the same workflow of the CSRF attack after fixing the flaw, which now doesn't delete the review for the story with id `1`. Steps 1 and 2 are identical to the steps before fixing the flaw, but step 3 is different because the review for the story with id `1` has not been deleted.

  1. Alredy having logged in as the user `admin`, we can see the review for the story with id `1` (which name is `The poisoned cookie`).

  ![CSRF Flaw after fix (1/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-after-1.png)

  2. In the HTTP server running in port `9000`, we open the file `csrf.html` which contains the malicious code that will try to delete the review for the story with id `1`.

  ![CSRF Flaw after fix (2/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-after-2.png)

  3. Reload the original page where we are logged in as the user `admin` and we can see that the review for the story with id `1` has not been deleted.

  ![CSRF Flaw after fix (3/3)](https://github.com/LaurenYS/cybersecuritybase.mooc.fi2026/tree/main/screenshots/flaw-5-after-3.png)
