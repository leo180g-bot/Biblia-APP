Name:           biblia-app
Version:        1.0.0
Release:        1%{?dist}
Summary:        Aplicación de escritorio para leer la Biblia
License:        MIT
URL:            https://github.com/leo180g-bot/Biblia-APP
BuildArch:      noarch
Source0:        %{name}-%{version}.tar.gz

Requires:       python3 >= 3.8
Requires:       python3-gobject
Requires:       gtk3
Requires:       webkit2gtk4.1
Recommends:     wl-clipboard

%description
Biblia-APP es una aplicación de escritorio para Linux para leer la Biblia,
confesiones de fe y catecismos.

Este paquete no incluye módulos de Biblias, confesiones ni catecismos.
Esos contenidos se descargan desde GitHub y se guardan en el directorio
de datos del usuario.

%prep
%setup -q

%install
rm -rf %{buildroot}
install -d %{buildroot}/usr/share/biblia-app
install -d %{buildroot}/usr/bin
install -d %{buildroot}/usr/share/applications
install -d %{buildroot}/usr/share/doc/biblia-app

install -m 0644 biblia_app.py %{buildroot}/usr/share/biblia-app/biblia_app.py
install -m 0644 main.py %{buildroot}/usr/share/biblia-app/main.py
install -m 0644 index.html %{buildroot}/usr/share/biblia-app/index.html
install -m 0644 actualizar_biblias.py %{buildroot}/usr/share/biblia-app/actualizar_biblias.py
install -m 0644 actualizar_confesiones.py %{buildroot}/usr/share/biblia-app/actualizar_confesiones.py
[ -f biblias-info.json ] && install -m 0644 biblias-info.json %{buildroot}/usr/share/biblia-app/biblias-info.json || :
[ -f README.md ] && install -m 0644 README.md %{buildroot}/usr/share/doc/biblia-app/README.md || :

cat > %{buildroot}/usr/bin/biblia-app <<'EOF'
#!/usr/bin/env bash
exec python3 /usr/share/biblia-app/biblia_app.py "$@"
EOF
chmod 0755 %{buildroot}/usr/bin/biblia-app

cat > %{buildroot}/usr/share/applications/biblia-app.desktop <<'EOF'
[Desktop Entry]
Type=Application
Version=1.0
Name=Biblia
Comment=Leer la Biblia, confesiones de fe y catecismos
Exec=biblia-app
Icon=accessories-dictionary
Terminal=false
Categories=Education;Literature;Utility;
Keywords=Biblia;Bible;Confesiones;Catecismos;
StartupNotify=true
EOF

%files
/usr/bin/biblia-app
/usr/share/biblia-app/
/usr/share/applications/biblia-app.desktop
/usr/share/doc/biblia-app/

%changelog
* Thu Dec 03 2026 Biblia-APP <noreply@localhost> - 1.0.0-1
- Empaquetado inicial
