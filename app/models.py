from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List


# Persistent models (stored in database)
class Song(SQLModel, table=True):
    __tablename__ = "songs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200, index=True)
    artist: str = Field(max_length=100, index=True)
    genre: str = Field(max_length=50, index=True)
    lyrics: str = Field(max_length=10000)
    audio_url: str = Field(max_length=500)
    duration_seconds: Optional[int] = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)

    # Relationships
    playlists: List["PlaylistSong"] = Relationship(back_populates="song")
    favorites: List["UserFavorite"] = Relationship(back_populates="song")


class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True, index=True)
    email: str = Field(max_length=255, unique=True, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    display_name: str = Field(max_length=100)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

    # Relationships
    playlists: List["Playlist"] = Relationship(back_populates="user")
    favorites: List["UserFavorite"] = Relationship(back_populates="user")
    sessions: List["KaraokeSession"] = Relationship(back_populates="user")


class Playlist(SQLModel, table=True):
    __tablename__ = "playlists"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: str = Field(default="", max_length=500)
    user_id: int = Field(foreign_key="users.id")
    is_public: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="playlists")
    songs: List["PlaylistSong"] = Relationship(back_populates="playlist")


class PlaylistSong(SQLModel, table=True):
    __tablename__ = "playlist_songs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    playlist_id: int = Field(foreign_key="playlists.id")
    song_id: int = Field(foreign_key="songs.id")
    position: int = Field(default=0, ge=0)
    added_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    playlist: Playlist = Relationship(back_populates="songs")
    song: Song = Relationship(back_populates="playlists")


class UserFavorite(SQLModel, table=True):
    __tablename__ = "user_favorites"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    song_id: int = Field(foreign_key="songs.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="favorites")
    song: Song = Relationship(back_populates="favorites")


class KaraokeSession(SQLModel, table=True):
    __tablename__ = "karaoke_sessions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    song_id: int = Field(foreign_key="songs.id")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)
    duration_played_seconds: Optional[int] = Field(default=None, ge=0)

    # Relationships
    user: User = Relationship(back_populates="sessions")
    song: Song = Relationship()


class Genre(SQLModel, table=True):
    __tablename__ = "genres"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=50, unique=True, index=True)
    description: str = Field(default="", max_length=200)
    color_code: Optional[str] = Field(default=None, max_length=7, regex=r"^#[0-9A-Fa-f]{6}$")
    is_active: bool = Field(default=True)


# Non-persistent schemas (for validation, forms, API requests/responses)
class SongCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    artist: str = Field(max_length=100)
    genre: str = Field(max_length=50)
    lyrics: str = Field(max_length=10000)
    audio_url: str = Field(max_length=500)
    duration_seconds: Optional[int] = Field(default=None, ge=0)


class SongUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=200)
    artist: Optional[str] = Field(default=None, max_length=100)
    genre: Optional[str] = Field(default=None, max_length=50)
    lyrics: Optional[str] = Field(default=None, max_length=10000)
    audio_url: Optional[str] = Field(default=None, max_length=500)
    duration_seconds: Optional[int] = Field(default=None, ge=0)
    is_active: Optional[bool] = Field(default=None)


class SongSearch(SQLModel, table=False):
    query: Optional[str] = Field(default=None, max_length=200)
    artist: Optional[str] = Field(default=None, max_length=100)
    genre: Optional[str] = Field(default=None, max_length=50)
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50)
    email: str = Field(max_length=255)
    display_name: str = Field(max_length=100)


class UserUpdate(SQLModel, table=False):
    username: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    display_name: Optional[str] = Field(default=None, max_length=100)
    is_active: Optional[bool] = Field(default=None)


class PlaylistCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    description: str = Field(default="", max_length=500)
    is_public: bool = Field(default=False)


class PlaylistUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    is_public: Optional[bool] = Field(default=None)


class PlaylistSongAdd(SQLModel, table=False):
    song_id: int
    position: Optional[int] = Field(default=None, ge=0)


class GenreCreate(SQLModel, table=False):
    name: str = Field(max_length=50)
    description: str = Field(default="", max_length=200)
    color_code: Optional[str] = Field(default=None, max_length=7, regex=r"^#[0-9A-Fa-f]{6}$")


class KaraokeSessionStart(SQLModel, table=False):
    song_id: int


class KaraokeSessionComplete(SQLModel, table=False):
    duration_played_seconds: Optional[int] = Field(default=None, ge=0)
