---
paths:
  - "src/**/models/**"
  - "src/**/repositories/**"
---

# Database code rules

## Models

- Inherit from `fastapi_async_service.db.base.Base`.
- Declare every column and relationship with `Mapped[...]`, using
  `mapped_column()` or `relationship()`. Never use bare `Column()` or
  `declarative_base()`.
- Express nullability in the type: `Mapped[str]` is NOT NULL,
  `Mapped[str | None]` is nullable.
- Set `lazy="raise"` on relationships so a missing eager load fails loudly.
- Import each new model in `models/__init__.py`, or autogenerate will miss it.

```python
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    posts: Mapped[list["Post"]] = relationship(back_populates="author", lazy="raise")
```

## Repositories and sessions

- Receive an `AsyncSession` in the constructor. Never create engines or sessions
  here, and never import sync `Session`.
- All methods that touch the database are `async def`, and every session I/O
  call is awaited (`execute`, `scalar`, `scalars`, `get`, `flush`, `refresh`,
  `delete`). `add()` is not awaited.
- Build queries with `select()`, `insert()`, `update()`, `delete()`. No
  `session.query()`.
- Eager load what the caller will read (`selectinload` for collections,
  `joinedload` for many-to-one). Do not query inside a loop.
- `flush()` here; leave `commit()` to the caller.
- Bind all values as parameters. Never build SQL with f-strings.
- Any sessionmaker must use `expire_on_commit=False`.

```python
class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email).options(selectinload(User.posts))
        return await self._session.scalar(stmt)
```
