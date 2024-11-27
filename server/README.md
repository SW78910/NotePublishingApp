# Server Overview

The `./server` directory holds the backend for the application. A brief summary of its structure is as follows - 

- There's a model hierarchy of Site > Space > Page > Card > Block > Block (blocks can have child blocks).
- Furthermore, Users have 1 Site, and Site represents the homepage of the User. All other relationships are 1 to many.
- A site can't be deleted. It's essentially tied to the user, so will only get deleted when a user gets deleted.
- The OOP structure of the models is a bidirectional tree. Models have a parent field and a children field. Parent is 
  maintained via relationships at the database level, but children is just maintained in the application code.

## Limitations of the current backend

### General Limitations and notes - 
- We have no versions, or last created/updated times on our blocks. This doesn't seem like a necessary feature for
  MVP.
- Passwords are capped at 72 chars.
- Timezones are standardized to be UTC and timezone aware. This is in both all pydantic models and the db. If they 
  aren't both of these things, an error is thrown.
- UUID's in the db are just a string type, not a UUID type. We don't actually standardize UUIDs in the backend. We 
  create nearly all of them in the frontend, and pass them into the backend. But cause this is MVP, and it makes testing
  harder, we don't add validation in the backend. We could change this at a later date.
- Pydantic model validators account for most errors if the user was sensible. If they've done something really dumb,
  and it would be caught by the db or another area, we let it be caught there.
- Components don't have sub-URLs. These will be generated from the title of the component. 
- I've just integration tested and haven't unit tested.

### Transactions Limitations
- When passing in operations to the backend, the fields must be lowercase. Case matters.
- We could possibly enforce that if you were to update the parent of a component, you must also update the child of the 
  previous parent. And vice versa. This could be ensured via the transaction manager. Right now, we're leaving this to
  the frontend to batch the correct transactions. For MVP, this isn't needed though.
- On the TransactionPost endpoint, we currently just return { txId: string, success: bool } instead of the return schemas of the
  updated records. This is simpler as the frontend doesn't need the records, although possibly makes testing less robust.

### Current Trash System - 
So all our components have 3 deletion fields - 

  1. deleted, which is the field that soft deletes the component.
  2. deleted_at, which is the time of soft deletion.
  3. deleted_by_parent, which determines if something was recursively deleted or not.

- This essentially means if someone deletes a component, then deletes another component later that was the parent of 
  the initial component - 2 deletion operations are created. The parent component in both those operations will have
  deleted_by_parent as False, whereas every component under them will have deleted_by_parent as True. 
- When you recursively delete or undelete, if you reach a node in the tree which has deleted_by_parent as False, you
  skip it. This means that when you're deleting or undeleting, operations are kept separate. And when a user fetches all
  their trash, if there's a deleted hierarchy within which there's a hierarchy that was deleted in a separate deletion
  operation, only the parent hierarchy is shown.

- When we call the backend to get trash for a user, the backend returns only the parent items that're deleted, and the
  name of their parents. This means we can display all the deleted parent items, and the filepath of their parent.

There are a few limitations of this system that could be upgraded -
  1. We could return the full parent filepaths of items in the trash. Right now we return just the parent for pages/cards
     and nothing for spaces.
  2. Right now, when you undelete something, you return a boolean. This means you then have to do a subsequent 
     recursive get call to get the undeleted item. 
  3. The get trash endpoint - if you pass in a false user it doesn't return an error, just empty trash. This is fine for
     MVP though.
  4. Lastly, space has a deleted_by_parent field on it even though it can never be deleted by parent. In the future it
     may be worth refactoring this out and adding model logic into my undelete and delete recursively endpoints. But for 
     MVP this is fine. 

### Auth Limitations - 
- We don't currently use Auth 2.0.
- We currently just create a JWT token that lasts for 4h when the user logs in and return it to the frontend to be 
  stored in local storage. This token contains the user's ID, and is passed into all subsequent requests.
- Right now we check if a user is confirmed before they can be deleted. 
- We can only hard delete a user, not soft delete. To set up soft delete with a hard delete after 30days this would mean
  using background tasks, which is quite difficult in production with Python. So for now, just hard delete. 
- Whenever we fetch components, we always check by component uuid and user id. However, we don't check if that user is
  deleted or not. This isn't an issue as we only have hard delete user functionality. It also isn't a big deal generally
  as we can assume a user will only be logged in and able to hit these component endpoints if they aren't soft deleted.
  But it's something to think about.

### Model Structure Limitations - 
- Right now, the models are represented by a tree. However, we could look at doing something like an acyclic graph for
  more flexibility later down the line. 
- This is the structure used by Notion, in which I believe they made every object a block. It could be worth looking
  into this at a later date.
- Also, spaces could potentially be detached parent/child wise from sites. So the hierarchical tree would start at 
  the space model. This may limit the power of recursive gets, although we could just do spaces for a given user.

- We also currently use both parents and children. This is needed only for a few functions, as having the parent allows
  us to generate backward filepaths in the frontend, and checking if the parent is deleted when undeleting something. 
  It also helps with certain querying. However, possibly with a different model structure we wouldn't need both parents
  and children until we do roles and collaboration - like Notion.
- When getting recursively we also return a flat dictionary. This is only enabled because of the parent fields, and
  means the frontend should be able to operate with more ease.

- We also don't have unlimited nesting. As of right now, you can have pages within a space, and cards on that page. A 
  page is essentially a whiteboard of cards you can connect as you wish. In time, we may allow nesting cards within
  cards.
- It's also important to note that the site model is quite raw - with just a title and bio. The idea is this can be
  broadened over time and become more personalised to the user. They can add any high level features that represent
  their published works. For example, people they endorse. 
- We also can't update the private URL of the site right now. It's just a UUID.

- Currently, we have only multi-field indexes. uuid and user_id is one index. And uuid, user_id and deleted is the 
  other.
- We also rely on cascades at the db level through the userId and parent_uuid foreign keys when hard deleting something.
  
### Architecture Limitations - 
- The backend is currently in Python. Being an interpreted, single threaded language, this may need to be changed if
  we want to scale.
- First, there are certainly quicker languages. For example, Golang or Rust. We may want to look to a compiled
  language at a later date.
- Second, Python's GIL means it's single threaded. We'll need to configure a WSGI server to manage threads for the
  application. But within the actual application there's no possibility of parallel programming. This is another reason
  we may want to change language if we achieve scale.
- Third, Python's async libraries are very poor. This makes it impractical to do async programming with Python. Once we
  hit the point where we need to do async programming, it may be worth switching to Go or Rust.
- Another important point is that we're currently using Flask. So maybe at a later date we could switch to Django, 
  which has more async support. Even then though, doing async in Python isn't ideal.
- The main reason Python was chosen was cause this is an MVP, so getting feedback on the product is more important
  than scale. So ease of use was preferred to scale. This is potentially why Go could be a better option than Rust in
  the future. 

### Version Control and Error Handling
- So this backend uses version control. That means each component record in the db has a version field. Whenever we make
  a change to the db, as we get the record to update from the db we save its version. When updating the record, we
  check the record in the db has the same version numbers as our saved value. This ensures no changes occurred to the db
  in the time between reading a record and updating it, and re-inserting it into the database.
- We don't do this when creating or hard deleting a record. When creating, version defaults to 0.
- If a version mismatch occurs, a special error called the TransactionConflictError is raised. This has a status code 
  of 409.

- One potential future change is that right now we batch transactions and write each one to the db one by one. We spread
  the database session over the whole transaction batch to ensure all are committed or rolled back. We could however 
  have the database methods take in a batch of changes. So we create a batch of update record maps from a batch of 
  transactions, then write them all to the db at once. 
- This would mean introducing an in memory key-value store to track versions.

### Get Limitations - 
- We don't currently have a batched get endpoint which takes in pointers. Get recursive serves this purpose, as well as
  get all by conditions, so for now it doesn't seem as if a batched get via pointers endpoint is needed.
- The reason we don't have this batched get via pointers endpoint is because it would assume we know the records we want before
  we hit the backend. But this works by the loaders pulling from the backend, updating the caches, but us using the caches for 
  quick loads/optimistic updates. With this in mind, there's not really a situation where we know the records we need but only
  have the pointers

- Note - the get all by conditions endpoint doesn't throw an error if the conditions are wrong or the user is wrong and nothing is 
  found. This is fine for MVP.

