%{!?ngx_ver: %global ngx_ver 1.31.11}
%{!?ngx_rel: %global ngx_rel 1}

%global brotli_commit 53e0fb55f250f48fe80c0ddbf6c0f7103cdbaae1
%global zstd_commit   057a7d339af1111d04b5a9ac5ae9b0250d17cd94
%global brotli_dir    ngx_brotli-%{brotli_commit}
%global zstd_dir      zstd-nginx-module-%{zstd_commit}
%global moddir        %{_libdir}/nginx/modules
%global _lto_cflags   %{nil}

Name:           nginx-module-compression
Version:        %{ngx_ver}
Release:        1%{?dist}
Summary:        Brotli and Zstandard dynamic modules for nginx.org mainline
License:        BSD-2-Clause
URL:            https://nginx.org

Source0:        https://nginx.org/packages/mainline/centos/10/SRPMS/nginx-%{ngx_ver}-%{ngx_rel}.el10.ngx.src.rpm#/nginx-%{ngx_ver}.srpm
Source1:        https://github.com/google/ngx_brotli/archive/%{brotli_commit}/%{brotli_dir}.tar.gz
Source2:        https://github.com/tokers/zstd-nginx-module/archive/%{zstd_commit}/%{zstd_dir}.tar.gz

BuildRequires:  brotli-devel
BuildRequires:  cpio
BuildRequires:  gcc
BuildRequires:  libzstd-devel
BuildRequires:  make
BuildRequires:  pcre2-devel
BuildRequires:  zlib-devel

%description
Brotli and Zstandard dynamic modules built against nginx.org mainline.

%package -n nginx-module-brotli
Summary:        Brotli dynamic modules for nginx
Requires:       nginx-r%{ngx_ver}

%description -n nginx-module-brotli
ngx_brotli filter and static modules for nginx %{ngx_ver}.

%package -n nginx-module-zstd
Summary:        Zstandard dynamic modules for nginx
Requires:       nginx-r%{ngx_ver}

%description -n nginx-module-zstd
Zstandard filter and static modules for nginx %{ngx_ver}.

%prep
%setup -q -c -T
rpm2cpio %{SOURCE0} | cpio -idm --quiet '*nginx-%{ngx_ver}.tar.gz'
tar -xf nginx-%{ngx_ver}.tar.gz
tar -xf %{SOURCE1}
tar -xf %{SOURCE2}
mkdir -p %{brotli_dir}/deps/brotli/c/include
ln -s %{_includedir}/brotli %{brotli_dir}/deps/brotli/c/include/brotli
sed -i 's/-Werror//g' nginx-%{ngx_ver}/auto/cc/gcc
sed -i 's/-l:libzstd\.a/-lzstd/g' %{zstd_dir}/filter/config %{zstd_dir}/static/config

%build
cd nginx-%{ngx_ver}
./configure \
    --with-compat \
    --with-cc-opt="%{optflags}" \
    --with-ld-opt="%{build_ldflags}" \
    --add-dynamic-module=../%{brotli_dir} \
    --add-dynamic-module=../%{zstd_dir}
%make_build modules

%install
install -d %{buildroot}%{moddir}
install -pm 0755 nginx-%{ngx_ver}/objs/*.so %{buildroot}%{moddir}/

%files -n nginx-module-brotli
%license %{brotli_dir}/LICENSE
%{moddir}/ngx_http_brotli_filter_module.so
%{moddir}/ngx_http_brotli_static_module.so

%files -n nginx-module-zstd
%license %{zstd_dir}/LICENSE
%{moddir}/ngx_http_zstd_filter_module.so
%{moddir}/ngx_http_zstd_static_module.so
